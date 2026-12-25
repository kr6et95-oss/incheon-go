"""지도 위 랜드마크를 걸어보기 장면과 같은 설계로 다시 만듭니다: 지도에서 보던 건물과 걸어 들어간 건물이 같은 모습이 되도록.

건물은 걸어보기 장면을 짓는 코드를 그대로 불러 쓰고(tools/dapdong_cathedral.py 등), 둘레 터는 장면의 배치를 지도 크기에 맞게 줄여 그려요.
답동성당은 본체 코드를 바로 부르고, 나머지는 걸어보기 장면 전체를 (저장 없이) 한 번 지은 뒤 그 자리만 오려 와요(HARVEST 폴더에 .pkl 로 남겨 다시 써요).
사용: cd tools; HARVEST=/tmp/harvest GLB_PACK_CACHE=… python3 -B make_map_from_walk.py [dapdong munhaksan …]
     python3 -B make_map_from_walk.py --harvest campmarket      (장면 하나 거두기)
"""
import math, os, pickle, runpy, sys
from collections import defaultdict
import numpy as np
from glbkit import *
from glbkit import _soft
from sitekit import *
import glbkit

G = lambda h: hexcol(h)


def plain(m):
    """걸어보기 전용 재질 번호를 떼어 지도 재질로."""
    m.c = [np.round(np.asarray(c, float)[:3], 4) + 3e-5 for c in m.c]; assert (glbkit.tags_of(np.array(m.c)) == 255).all(); return m


def put(M, m, dx, dy, dz):
    b = len(M.p); M.p.extend(np.asarray(p, float) + np.array([dx, dy, dz]) for p in m.p); M.c.extend(m.c); M.i.extend(i + b for i in m.i)


# ── 걸어보기 장면에서 오려 오기 ─────────────────────────────────────────
HERE = os.path.dirname(os.path.abspath(__file__)); HDIR = os.environ.get("HARVEST", "/tmp/harvest")


def harvest(scene):
    """걸어보기 생성 코드(make_walk_<scene>.py)를 저장 없이 돌려 모형(점·색·삼각형)과 움직이는 조각을 거둬요. 사람은 빼요."""
    from PIL import ImageFont
    out, ex, tt = {}, {}, ImageFont.truetype
    ImageFont.truetype = lambda f, *a, **k: tt(f if os.path.exists(str(f)) else "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", *a, **k)
    def grab(mesh, name):
        m = glbkit.split_people(mesh)[0]
        if not len(m.i): return
        I = np.asarray(m.i, np.int64).reshape(-1, 3); u, inv = np.unique(I.ravel(), return_inverse=True)
        out.setdefault(name, []).append((np.asarray(m.p, np.float32)[u], np.asarray([c[:3] for c in m.c], float)[u], inv.reshape(-1, 3).astype(np.int32)))
    glbkit.save_tile_groups = lambda groups, path, name, extras=None: [grab(m, q) for m, q, _ in groups]
    glbkit.save_tiles = lambda mesh, path, name, tile=160.0, extras=None: grab(mesh, name)
    def parts_(parts, path, name, extras=None): ex["parts"] = [(n, k, np.asarray(m.p, np.float32), np.asarray([c[:3] for c in m.c]), np.asarray(m.i, np.int64).reshape(-1, 3), pos, yaw) for n, k, m, pos, yaw, _ in parts if len(m.i)]; ex["extras"] = extras
    glbkit.save_parts = parts_
    fol_ = {}
    def save_(self, path, name="walk", *a, **k):                          # 한 덩어리로 저장하는 장면(광성보): 나무·덤불 표시는 목록으로 빼고 모형만
        for v in glbkit.FOLIAGE.values(): v.clear()
        q = glbkit.take_foliage(self); fol_.update({k_: list(v) for k_, v in glbkit.FOLIAGE.items()}); [v.clear() for v in glbkit.FOLIAGE.values()]; grab(q, "walk")
    glbkit.Mesh.save = save_
    os.environ["FOLIAGE"] = "1"; tmp = os.path.join(HDIR, "out"); os.makedirs(tmp, exist_ok=True); import shutil
    for f in os.listdir(os.path.join(HERE, "..", "assets", "walk")):                                    # 장면 코드가 저장한 파일을 다시 읽는 자리가 있어 지금 파일을 놓아 둬요
        if f.endswith(".glb"): shutil.copy(os.path.join(HERE, "..", "assets", "walk", f), tmp)
    sys.argv = [f"make_walk_{scene}.py", os.path.join(tmp, f"{scene}.glb")]; runpy.run_path(os.path.join(HERE, f"make_walk_{scene}.py"), run_name="__main__")
    if fol_: ex.setdefault("extras", {})["foliage"] = fol_
    pickle.dump((out, ex), open(os.path.join(HDIR, f"{scene}.pkl"), "wb"))


_SC = {}
def scene_of(s):
    if s not in _SC: _SC[s] = pickle.load(open(os.path.join(HDIR, f"{s}.pkl"), "rb"))
    return _SC[s]


def crop(M, s, poly, at, base, only=None, skip=None, warp=None, fade=7.0, small=.16, ymin=None, clean=None, thin=1.0, drop=(), fade_y=1.8, houses=(), rigid=0.0):
    """장면 s 에서 다각형 poly(장면 좌표) 안만 오려, 장면의 (at x, at z, 높이 base) 가 모형의 (0, 0, 0) 이 되게 옮겨 M 에 담아요.
    warp(x, z, y) → 새 높이(base 를 뺀 뒤). rigid: 이보다 작은 낱개(가로등·의자·돌기둥·계단 한 칸)는 찌그러뜨리지 않고 발치만 옮겨요. fade: 가장자리에서 흩어지는 폭(m). small: 이보다 작은 낱개 조각은 버려요. clean(c, P, I): 남길 삼각형."""
    from shapely import contains_xy, points, distance
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    for name, lst in scene_of(s)[0].items():
        if only and not any(q in name for q in only): continue
        if skip and any(q in name for q in skip): continue
        for P, C, I in lst:
            P = np.asarray(P, float); c = P[I].mean(1); near = contains_xy(poly, P[I][:, :, 0], P[I][:, :, 2]).any(1); inside = contains_xy(poly, c[:, 0], c[:, 2])
            n_ = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); flat_ = np.abs(n_[:, 1]) > .55 * (np.linalg.norm(n_, axis=1) + 1e-9); keep = inside | (near & flat_ & (np.ptp(P[I][:, :, [0, 2]], 1).max(1) > 2))    # 땅처럼 넓은 면은 걸치기만 해도 가져와 잘게 나눈 뒤 잘라요
            if ymin is not None: keep &= P[I][:, :, 1].max(1) > ymin
            if clean is not None: keep &= clean(c, P, C, I)
            for h in houses:                                                                              # 가장자리에 걸친 집은 통째로 빼요
                if not h["keep"]: keep &= ~(contains_xy(h["poly"], c[:, 0], c[:, 2]) & (P[I][:, :, 1].max(1) > h["low"] + (.0 if h.get("all", True) else .6)))
            for x0, z0, x1, z1, y0 in drop: keep &= ~((c[:, 0] > x0) & (c[:, 0] < x1) & (c[:, 2] > z0) & (c[:, 2] < z1) & (P[I][:, :, 1].max(1) > y0))
            mark = (np.abs(C[:, 0] - glbkit._FR) < 1e-7) & (np.abs(C[:, 1] - glbkit._FG) < 1e-7); tm = mark[I[:, 0]] & mark[I[:, 1]]
            I_ = I[keep & ~tm]
            LB = None
            if small and len(I_):
                key = np.round(P / .002).astype(np.int64); _, v = np.unique(key, axis=0, return_inverse=True); v = v.ravel(); T = v[I_]; n = v.max() + 1
                lab = connected_components(coo_matrix((np.ones(len(T) * 2), (np.r_[T[:, 0], T[:, 1]], np.r_[T[:, 1], T[:, 2]])), shape=(n, n)), directed=False)[1][T[:, 0]]
                lo, hi = np.full((lab.max() + 1, 3), 1e9), np.full((lab.max() + 1, 3), -1e9); Q = P[I_]; np.minimum.at(lo, lab, Q.min(1)); np.maximum.at(hi, lab, Q.max(1)); s_ = small if isinstance(small, tuple) else (small, small); ok_ = np.linalg.norm(hi - lo, axis=1)[lab] >= np.where(hi[lab][:, 1] - lo[lab][:, 1] < 2.2, s_[0], s_[1]) if rigid else np.linalg.norm(hi - lo, axis=1)[lab] >= np.where(hi[lab][:, 1] - base < 2.2, s_[0], s_[1]); I_ = I_[ok_]; LB = lab[ok_]
            if (keep & tm).any():                                                                          # 나무·덤불 표시: 가장자리 바로 옆은 빼고, thin 만큼 솎아요
                J = I[keep & tm]; q = P[J[:, 0]]; J = J[(distance(points(q[:, 0], q[:, 2]), poly.exterior) > max(3.0, fade * .6)) & (np.abs(np.sin(q[:, 0] * 12.9 + q[:, 2] * 78.2) * 43758.5) % 1 < thin)]; I_ = np.concatenate([I_, J]); LB = None if LB is None else np.r_[LB, np.full(len(J), -1)]
            if not len(I_): continue
            # 가장자리 띠의 큰 면을 잘게 나눠 곱게 흩어지게
            T, K = P[I_], C[I_]; isM = mark[I_].all(1) | (mark[I_[:, 0]] & mark[I_[:, 1]])
            edge = poly.exterior; LB = np.full(len(T), -1) if LB is None else LB
            for _ in range(5):
                L = np.linalg.norm(T - np.roll(T, -1, 1), axis=2).max(1); d = distance(points(T[:, :, 0].mean(1), T[:, :, 2].mean(1)), edge); big = (L > 2.2) & (d < max(fade, .5) + L) & ~isM
                if not big.any(): break
                a, b_ = T[big], K[big]; ab, bc, ca = [(a[:, q] + a[:, (q + 1) % 3]) / 2 for q in range(3)]
                T = np.concatenate([T[~big], np.stack([a[:, 0], ab, ca], 1), np.stack([ab, a[:, 1], bc], 1), np.stack([ca, bc, a[:, 2]], 1), np.stack([ab, bc, ca], 1)])
                K = np.concatenate([K[~big], np.stack([b_[:, 0]] * 3, 1), np.stack([b_[:, 1]] * 3, 1), np.stack([b_[:, 2]] * 3, 1), np.stack([b_[:, 0], b_[:, 1], b_[:, 2]], 1)]); isM = np.concatenate([isM[~big], np.zeros(big.sum() * 4, bool)]); LB = np.r_[LB[~big], np.tile(LB[big], 4)]
            k_in = contains_xy(poly, T[:, :, 0].mean(1), T[:, :, 2].mean(1)) | isM; T, K, isM, LB = T[k_in], K[k_in], isM[k_in], LB[k_in]
            X = T.reshape(-1, 3); Kf = K.reshape(-1, 3); mk = np.repeat(isM, 3); dv = distance(points(X[:, 0], X[:, 2]), edge) * np.where(contains_xy(poly, X[:, 0], X[:, 2]), 1, -1)
            y = X[:, 1] - base; y = np.array([warp(a, b_, q) for a, b_, q in zip(X[:, 0], X[:, 2], y)]) if warp and len(y) and not getattr(warp, "vec", False) else (warp(X[:, 0], X[:, 2], y) if warp else y)
            if rigid and warp and len(LB) and (LB >= 0).any():
                a_ = LB >= 0; L_ = LB[a_]; Q = T[a_]; n = L_.max() + 1; lo, hi = np.full((n, 3), 1e9), np.full((n, 3), -1e9); np.minimum.at(lo, L_, Q.min(1)); np.maximum.at(hi, L_, Q.max(1)); mid = (lo + hi) / 2
                ok_ = (hi[:, 0] - lo[:, 0] < rigid) & (hi[:, 2] - lo[:, 2] < rigid) & (hi[:, 1] - lo[:, 1] > .12) & (hi[:, 1] > -1e8); dy = np.zeros(n); dy[ok_] = warp(mid[ok_, 0], mid[ok_, 2], lo[ok_, 1] - base) - (lo[ok_, 1] - base)
                Y = y.reshape(-1, 3); w_ = np.nonzero(a_)[0][ok_[L_]]; Y[w_] = T[w_][:, :, 1] - base + dy[LB[w_]][:, None]; y = Y.ravel()
            for h in houses:                                                                              # 집은 기울지 않게 통째로 옮겨 앉혀요
                if not h["keep"]: continue
                g = h["low"] + .8 - base; dy = float(warp(np.array([h["c"][0]]), np.array([h["c"][1]]), np.array([g]))[0]) - g; Y = y.reshape(-1, 3); m_ = contains_xy(h["poly"], T[:, :, 0].mean(1), T[:, :, 2].mean(1)); Y[m_] = T[m_][:, :, 1] - base + dy; y = Y.ravel()
            if mk.any() and warp:                                                                          # 나무 표시는 키가 줄지 않게: 밑동만 옮기고 위 점은 같은 만큼
                Y = y.reshape(-1, 3); O = (T[:, :, 1] - base); Y[isM] = Y[isM][:, :1] + (O[isM] - O[isM][:, :1]); y = Y.ravel()
            out = np.c_[X[:, 0] - at[0], y, X[:, 2] - at[1]]; plainC = np.round(Kf, 4) + 3e-5
            u, inv = np.unique(np.c_[np.round(out, 4), np.round(plainC, 4), mk], axis=0, return_index=True, return_inverse=True)[1:]
            b0 = len(M.p); k_ = np.clip(dv / fade, 0, 1) if fade else np.ones(len(X)); nr = np.cross(out.reshape(-1, 3, 3)[:, 1] - out.reshape(-1, 3, 3)[:, 0], out.reshape(-1, 3, 3)[:, 2] - out.reshape(-1, 3, 3)[:, 0])
            k_[~np.repeat(np.abs(nr[:, 1]) > .5 * (np.linalg.norm(nr, axis=1) + 1e-9), 3) | (y > fade_y)] = 1               # 벽·건물은 흩어지지 않고 땅만
            for q in u: M.p.append(out[q]); M.c.append(Kf[q] if mk[q] else glbkit.fade_col(plainC[q], k_[q]))
            M.i.extend((inv.ravel() + b0).tolist())


def crop_foliage(M, s, poly, at, base, warp=None, margin=3.0, thin=1.0, keep=None):
    """장면의 나무·덤불 목록(extras.foliage)에서 poly 안의 것을 표시로 옮겨 담아요."""
    from shapely import distance, points, contains_xy
    F = scene_of(s)[1]["extras"]["foliage"]; BK = ["azalea", "shrub", "hedge", "grass", "bed", "planter"]
    for key in ("trees", "bushes"):
        for q in F.get(key, []):
            x, y, z = q[:3]
            if not contains_xy(poly, x, z) or distance(points(x, z), poly.exterior) < margin or (keep and not keep(x, z, key)) or abs(math.sin(x * 12.9 + z * 78.2) * 43758.5) % 1 > thin: continue
            y1 = float(warp(np.array([x]), np.array([z]), np.array([y - base]))[0]) if warp else y - base
            if key == "trees": tree_mark(M, x - at[0], y1, z - at[1], q[3], glbkit.FOL_KINDS[int(q[4])])
            elif int(q[5]) < len(BK): bush_mark(M, x - at[0], y1, z - at[1], q[3], BK[int(q[5])], ratio=q[4])


def find_houses(s, poly, only=None, tall=4.0, margin=7.0, skip=None):
    """장면에서 집 자리 찾기: 높고 넓은 벽면을 모아 한 채씩 묶어요. 다각형 안쪽에 넉넉히 든 집만 남기고(keep) 나머지는 빼요."""
    from shapely import contains_xy
    from shapely.geometry import MultiPoint
    from shapely.ops import unary_union
    H_ = []; A = poly.buffer(14)
    for name, lst in scene_of(s)[0].items():
        if only and not any(q in name for q in only): continue
        for P, C, I in lst:
            P = np.asarray(P, float); T = P[I]; c = T.mean(1); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(n, axis=1) + 1e-9
            m = contains_xy(A, c[:, 0], c[:, 2]) & (np.abs(n[:, 1]) / L < .1) & (np.ptp(T[:, :, 1], 1) > tall) & (np.maximum(np.ptp(T[:, :, 0], 1), np.ptp(T[:, :, 2], 1)) > 2.5) & (L / 2 > 8)
            if skip is not None: m &= ~skip(c)
            H_ += [(MultiPoint(t[:, [0, 2]]).convex_hull.buffer(.35), t[:, 1].min()) for t in T[m]]
    U = unary_union([h[0] for h in H_]); U = list(getattr(U, "geoms", [U])) if not U.is_empty else []; out = []; core = poly.buffer(-margin)
    for u in U:
        q = u.convex_hull.buffer(1.5); low = min(y for h, y in H_ if u.intersects(h)); out.append(dict(poly=q, c=(q.centroid.x, q.centroid.y), low=low, keep=core.contains(q)))
    return out


def patch(M, s, houses, poly, at, base, warp, col, grow=1.6):
    """빼낸 집 자리(와 그 둘레 틈)에 둘레 풀밭 높이를 이어 땅을 메워요."""
    from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
    from shapely import contains_xy, distance, points
    from shapely.ops import unary_union
    area = unary_union([h["poly"].buffer(grow) for h in houses]).intersection(poly.buffer(-.5)); X = []
    if area.is_empty: return
    for lst in scene_of(s)[0].values():
        for P, CC_, I in lst:
            P = np.asarray(P, float); T = P[I]; c = T.mean(1); K = CC_[I].mean(1); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); up = np.abs(n[:, 1]) > .7 * (np.linalg.norm(n, axis=1) + 1e-9)
            m = contains_xy(poly.buffer(12), c[:, 0], c[:, 2]) & up & (K[:, 1] > K[:, 0] * 1.05) & (K[:, 1] > K[:, 2] * 1.15) & (np.linalg.norm(n, axis=1) > .6)
            for h in houses: m &= ~(contains_xy(h["poly"], c[:, 0], c[:, 2]) & (c[:, 1] > h["low"] + 2.2))
            X.append(T[m].reshape(-1, 3))
    X = np.unique(np.round(np.concatenate(X), 2), axis=0); f1, f2 = LinearNDInterpolator(X[:, [0, 2]], X[:, 1]), NearestNDInterpolator(X[:, [0, 2]], X[:, 1]); st = 1.25
    x0, z0, x1, z1 = area.bounds; gx, gz = np.arange(x0, x1 + st, st), np.arange(z0, z1 + st, st); GX, GZ = np.meshgrid(gx, gz); Y = f1(GX, GZ); Y = np.where(np.isnan(Y), f2(GX, GZ), Y); W = np.array(warp(GX.ravel(), GZ.ravel(), Y.ravel() - base)).reshape(Y.shape) - .05
    cx, cz = (GX[:-1, :-1] + st / 2), (GZ[:-1, :-1] + st / 2); ins = contains_xy(area, cx.ravel(), cz.ravel()).reshape(cx.shape)
    for a, b in zip(*np.nonzero(ins)):
        q = [np.array([GX[u, v] - at[0], W[u, v], GZ[u, v] - at[1]]) for u, v in ((a, b), (a + 1, b), (a + 1, b + 1), (a, b + 1))]; c_ = mix(col, C["grass2"], float(_soft(cx[a, b], cz[a, b], 6.0)) * .6); e_ = float(np.clip(distance(points(cx[a, b], cz[a, b]), poly.exterior) / 5, 0, 1)); M.quad(q[0], q[1], q[2], q[3], glbkit.fade_col(np.round(np.asarray(c_, float), 4) + 3e-5, e_))


def edge_warp(poly, width, floor=.04, lift=0.0):
    """가장자리로 갈수록 지도 높이로 내려앉는 땅: 언덕 한 조각이 봉긋하게 앉아요."""
    from shapely import distance, points, contains_xy
    def f(x, z, y): d = distance(points(x, z), poly.exterior) * np.where(contains_xy(poly, x, z), 1, 0); t = np.clip(d / width, 0, 1); return np.maximum(floor, (y + lift) * t * t * (3 - 2 * t))
    return vec(f)


def add_part(M, s, name, at, base, pos=None, yaw=None, low=None):
    """장면의 움직이는 조각 하나를 멈춘 모습으로 담아요."""
    for n, k, P, C, I, p, w in scene_of(s)[1]["parts"]:
        if n != name: continue
        p = np.asarray(p if pos is None else pos, float); w = w if yaw is None else yaw; c_, s_ = math.cos(w), math.sin(w); Q = np.asarray(P, float); X = np.c_[Q[:, 0] * c_ + Q[:, 2] * s_, Q[:, 1], -Q[:, 0] * s_ + Q[:, 2] * c_] + p - np.array([at[0], base, at[1]])
        b = len(M.p); M.p.extend(X); M.c.extend(np.round(np.asarray(C, float), 4) + 3e-5); M.i.extend((np.asarray(I) + b).ravel().tolist()); return
    raise KeyError(name)


def blobby(cx, cz, a, b, wob=.05, seed=0, n=3.2, k=72):
    from shapely.geometry import Polygon
    P = []
    for t in np.linspace(0, 2 * math.pi, k, endpoint=False):
        c, s = abs(math.cos(t)) / a, abs(math.sin(t)) / b; r = (c ** n + s ** n) ** (-1 / n) * (1 + wob * math.sin(3 * t + seed) + wob * .6 * math.sin(7 * t + 2 * seed)); P.append((cx + r * math.cos(t), cz + r * math.sin(t)))
    return Polygon(P)


def munhaksan(M, rng):
    """꼭대기 마당·표지석·데크·성벽·역사관·봉수대. 산허리 아래(높이 36 아래)는 잘라 지도 땅에 앉혀요."""
    crop(M, "munhaksan", blobby(0, 0, 104, 92, seed=2), (0, 0), 33.5, fade=12, small=.24, thin=.42, warp=vec(lambda x, z, y: np.maximum(.05, y - 6 * (1 - np.exp(-np.maximum(y, 0) / 6)))))


def vec(f): f.vec = True; return f


def campmarket(M, rng):
    """정문 광장과 잔디, 은행나무 길, 철망 담 너머 주물공장(크림색 벽, 굴뚝 두 개)."""
    crop(M, "campmarket", blobby(5, -9, 95, 105, seed=1, n=6, wob=.03), (0, -9), -.04, fade=9, small=(1.35, .45), drop=[(76, -130, 160, -86, .3), (-160, -130, -74, -50, .3), (92, 20, 130, 60, .3)])


def gwangseongbo(M, rng):
    """안해루(성문과 누각)와 바로 북쪽의 광성돈대, 들머리 길과 솔숲. 실제 자리와 방향 그대로예요."""
    crop(M, "gwangseongbo", blobby(-102, -23, 45, 55, seed=3, n=6, wob=.04), (-95, 0), 8.6, fade=9, small=.12, warp=vec(lambda x, z, y: np.where(y < .8, np.maximum(y, 0) * .5 + .05, y)))
    crop_foliage(M, "gwangseongbo", blobby(-102, -23, 45, 55, seed=3, n=6, wob=.04), (-95, 0), 8.6, warp=vec(lambda x, z, y: np.maximum(y, .05)), margin=4.0, thin=.8)


def lock(M, rng):
    """갑문: 관제탑·갑거 마당·문·배. 마당을 지도 위로 조금 올리고(물 위 2.4 m) 갑거 물은 지도 높이에."""
    from shapely.geometry import Polygon
    th = math.radians(12.7); O = np.array([-352.2, 1184.7]); L = lambda u, v: (O[0] + u * math.cos(th) - v * math.sin(th), O[1] + u * math.sin(th) + v * math.cos(th)); up = 1.6
    poly = Polygon([L(-250, -98), L(268, -98), L(268, 104), L(-250, 104)])
    crop(M, "lock", poly, O, -up, only=("lock-walk", "nowalk-lock"), fade=3.5, fade_y=3.2, small=(.7, .3), warp=vec(lambda x, z, y: np.maximum(y, .1)), clean=lambda c, P, C, I: P[I][:, :, 1].max(1) > -1.2)
    Q = lambda u, v, y: np.array([L(u, v)[0] - O[0], y, L(u, v)[1] - O[1]])
    CC = [G(c) for c in ("#e8e9e8", "#c3c7ca", "#8b9095", "#3b3f44", "#26282b", "#7a1c1c", "#1d3f74", "#6d7a86", "#cfc4ad")]; nc = 0
    for x, z, yaw, n, ci, y in scene_of("lock")[1]["extras"].get("cars", []):                             # 수출을 기다리는 자동차 줄(걸어보기 makeCars 와 같은 자리)
        a_ = math.radians(yaw)
        for q in range(int(n)):
            px, pz = x + q * 2.55 * math.cos(a_) - O[0], z - q * 2.55 * math.sin(a_) - O[1]; ux, uv = px * math.cos(th) + pz * math.sin(th), -px * math.sin(th) + pz * math.cos(th)
            if not (-246 < ux < 264 and -94 < uv < 100) or rng.random() < .12: continue
            c_ = CC[(q * 5 + int(ux)) % 9]; w = a_ + math.pi / 2; nc += 1; M.box((px, y + up + .2, pz), (4.3, .72, 1.8), c_, yaw=w); M.box((px, y + up + .9, pz), (2.2, .5, 1.55), G("#2b3138"), yaw=w, top=c_)
    print("cars", nc)
    for a in range(24):                                                                                   # 갑거 물
        u0, u1 = -186 + a * 18.6, -186 + (a + 1) * 18.6
        for v0, v1 in ((-36.4, -16.4), (5.0, 42.0)): M.quad(Q(u0, v1, .62), Q(u1, v1, .62), Q(u1, v0, .62), Q(u0, v0, .62), G("#3f7f9a"))
    for n in ("big0", "big1", "big2", "big3", "small0", "small1", "small2", "small3"): add_part(M, "lock", f"lk-gate-{n}", O, -up)
    add_part(M, "lock", "lk-ship", O, -up, pos=(L(212, 23.5)[0], -.4, L(212, 23.5)[1])); add_part(M, "lock", "lk-boat", O, -up, pos=(L(-80, -26.5)[0], -.6, L(-80, -26.5)[1]))


DAPDONG_SITE = [(-90, -47), (-82, -46), (-66, -52), (-47, -58), (-44.5, -65), (-8, -65), (-6.5, -60), (16, -58.5), (29, -51), (42, -43), (37.5, -27), (56, -16.5), (63, -10), (64, 22), (36, 31.5), (8, 30.5), (-14, 29.5), (-38, 30), (-47, 28), (-64, 27.5), (-70, 40), (-86, 46), (-101, 38), (-110, 12), (-106, -14)]
def dapdong(M, rng):
    """답동성당: 우현로에서 계단식 광장을 올라 언덕 위 성당까지. 본체는 tools/dapdong_cathedral.py 바깥 모습, 터는 걸어보기 장면 그대로.
    지도는 평평해서 언덕(실제 약 18 m)을 0.42 배로 낮추고, 가장자리는 길 높이로 내려앉혀 둘레 건물·길과 이어지게 해요. x = u − 23.8, z = v."""
    import dapdong_cathedral as DC
    from shapely import contains_xy
    from shapely.geometry import Polygon, box as B_
    at, base, k = (23.8, 0.0), -18.4, .42; po = Polygon(DAPDONG_SITE); ew = edge_warp(po, 9.0); w = vec(lambda x, z, y: ew(x, z, y * k)); church = B_(-3.2, -11.2, 48.6, 11.4)
    hs = []
    for q in ([(0.6, -55.7), (22.8, -52.9), (27.6, -50.4), (26.3, -39.4), (-1.1, -42.8)], [(-57.6, -51.5), (-46, -52.8), (-43.9, -35.6), (-55.6, -34.3)], [(-41.2, -47.4), (-11.2, -47.6), (-11.2, -60.9), (-41.2, -60.7)], [(-28, -46.5), (-18, -46.5), (-18, -35), (-28, -35)], [(34, 20), (52, 7), (62, 7), (62.5, 21), (35, 30)], [(5.5, -20.2), (20.5, -20.2), (20.5, -15.4), (5.5, -15.4)]):
        q = Polygon(q).buffer(1.2); ys = [P[I][:, :, 1][contains_xy(q, P[I].mean(1)[:, 0], P[I].mean(1)[:, 2])].min(1) for n, l in scene_of("dapdong")[0].items() if n == "dapdong-walk" for P, C, I in l]; low = float(np.percentile(np.concatenate(ys), 3)); hs.append(dict(poly=q, c=(q.centroid.x, q.centroid.y), low=low, keep=True)); print("house", round(q.centroid.x), round(low, 1))
    crop(M, "dapdong", po, at, base, skip=("dapdong-church", "walkin", "nowalk-ceil", "nowalk-pane"), fade=3.0, fade_y=1.2, small=(1.3, .7), warp=w, houses=hs, rigid=9.0, clean=lambda c, P, C, I: ~contains_xy(church, c[:, 0], c[:, 2]) | (P[I][:, :, 1].max(1) < .06))
    crop_foliage(M, "dapdong", po, at, base, warp=w, margin=2.0, keep=lambda x, z, k: k == "trees" or abs(x + z * 3.7) % 2 < 1.1)
    Y = float(w(np.array([20.0]), np.array([0.0]), np.array([-base]))[0]); o, mi, ART, L = Mesh(), Mesh(), [], defaultdict(list); DC.build_exterior(o, mi, ART, L); plain(o)
    for a in ART:                                                                                         # 창: 짙은 유리판
        p, q = np.array(a["at"], float), np.array([0, a["h"] / 2, 0]); d = np.array([math.cos(a["yaw"]), 0, -math.sin(a["yaw"])]) * a["w"] / 2; c = G("#33475c"); o.quad(p - d - q, p + d - q, p + d + q, p - d + q, c); o.quad(p + d - q, p - d - q, p - d + q, p + d + q, c)
    put(M, o, -at[0], Y, 0)


def paeru(M, rng):
    """중화가(패루): 문과 그 아래 길, 앞 큰길의 건널목. 양옆 건물은 지도 건물이 대신해요."""
    at = (-42.0, -11.7); po = blobby(at[0] + 1, at[1], 19, 14.5, seed=1, n=4, wob=.02)
    gate = lambda c: (c[:, 0] > -45.2) & (c[:, 0] < -39.2) & (c[:, 2] > -21) & (c[:, 2] < -2.8)
    crop(M, "chinatown", po, at, .02, fade=3.5, small=.05, warp=vec(lambda x, z, y: np.maximum(.03, y)), clean=lambda c, P, C, I: (P[I][:, :, 1].max(1) < .5) | gate(c) | ((c[:, 0] < -45) & (c[:, 1] < 1.3)))


def hongyemun(M, rng):
    """홍예문: 언덕을 깎아 낸 길과 돌문, 문 위 송학로, 옆 돌계단. 둘레 언덕은 지도 높이로 내려앉혀요."""
    at = (730.6, 82.6); po = blobby(at[0], at[1] + 2, 39, 43, seed=2, n=3); w = edge_warp(po, 15); hs = find_houses("chinatown", po, margin=6, skip=lambda c: (np.abs(c[:, 0] - 730.6) < 14) & (c[:, 2] > 38) & (c[:, 2] < 122))
    print("houses", [(round(h["c"][0]), round(h["c"][1]), h["keep"]) for h in hs])
    crop(M, "chinatown", po, at, 18.4, fade=5, small=.16, warp=w, houses=hs); patch(M, "chinatown", hs, po, at, 18.4, w, G("#7f9a4e")); crop_foliage(M, "chinatown", po, at, 18.4, warp=w, thin=.62)


def jemulpo(M, rng):
    """제물포구락부: 건물과 앞 층계, 뒤 언덕 한 조각."""
    at = (402.0, 95.0); po = blobby(403, 90, 30, 31, seed=3, n=3, wob=.03); w = edge_warp(po, 9)
    import json
    from shapely.geometry import Polygon
    from shapely import contains_xy
    club = Polygon(next(b["pts"] for b in json.load(open(os.path.join(HERE, "data", "chinatown_osm.json")))["buildings"] if b["name"] == "제물포구락부")).buffer(2.5)
    hs = find_houses("chinatown", po, margin=99, tall=3.0, skip=lambda c: contains_xy(club, c[:, 0], c[:, 2])); hs = [h for h in hs if not h["poly"].intersects(club.buffer(-2)) and h["c"][1] > 100]; print("houses", [(round(h["c"][0]), round(h["c"][1])) for h in hs])
    crop(M, "chinatown", po, at, 33.0, fade=5, small=.10, warp=w, houses=hs); crop_foliage(M, "chinatown", po, at, 33.0, warp=w, thin=.5, margin=4.5, keep=lambda x, z, k: k == "bushes" or not (386 < x < 420 and 74 < z < 112))


def sorae(M, rng):
    """소래포구: 실제 물가 선·두 철교 자리 위에, 걸어보기의 파란 지붕 어시장·파라솔·소래역사관·꼬마기차·고깃배를 놓아요."""
    from shapely.geometry import box as B_
    import make_sites2 as S2
    def bit(x0, z0, x1, z1, small):
        a, b = (x0 + x1) / 2, (z0 + z1) / 2; q = Mesh(); crop(q, "sorae", B_(x0, z0, x1, z1), (a, b), .1, fade=0, small=small, clean=lambda c, P, C, I: P[I][:, :, 1].max(1) > .16); return q
    hall, muse = bit(-94, -74, -28, -43.6, (1.7, 2.4)), bit(-150, -76, -102, -45.5, (.7, .9))
    def hook(m, c, n, yq):
        def put_(q, x, z, yaw, y=1.0): place(m, lambda t: (t.p.extend(q.p), t.c.extend(q.c), t.i.extend(q.i)), x, z, yaw, y)
        f = -n; yaw = math.atan2(f[0], f[1]); put_(hall, *(c + n * 1.5), yaw)                                   # 앞(+z)이 물가를 보게
        put_(muse, -9.0, 67.0, 1.2)                                                                    # 장도포대지 언덕과 철길 사이
    S2.SORAE_HOOK = hook; S2.sorae_port(M, rng)


def ganghwa_site(M, poly, at, base, k, rects, edge=9.0, fade=3.5, scene="ganghwa", thin=1.0):
    """강화 원도심 장면(make_walk_ganghwa.py)에서 한 곳을 오려요. rects = 집 자리(찌그러지지 않게 통째로 옮겨 앉혀요): [(다각형, 바닥 높이)…]"""
    from shapely import contains_xy
    ew = edge_warp(poly, edge); w = vec(lambda x, z, y: ew(x, z, y * k)); hs = [dict(poly=q, low=low, c=(q.centroid.x, q.centroid.y), keep=True) for q, low in rects]
    asph = np.array([G("#7c8085"), G("#868a8f"), G("#c9c4ba"), G("#b9b5aa")])[:, :3]                                                   # 찻길은 지도가 그려요
    road = lambda c, P, C, I: ~((np.abs(C[I].mean(1)[:, None, :3] - asph[None]).max(2).min(1) < .035) & (np.ptp(C[I].mean(1)[:, :3], axis=1) < .05) & (np.ptp(P[I][:, :, 1], axis=1) < .8))
    crop(M, scene, poly, at, base, skip=("walkin", "nowalk"), warp=w, fade=fade, fade_y=1.2, small=.05, houses=hs, rigid=5.0, clean=road, thin=thin)

def _fr(x, z, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    from shapely.geometry import Polygon
    return lambda u0, u1, v0, v1: Polygon([(x + u * c - v * s, z + u * s + v * c) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])

def goryeogung(M, rng):
    """고려궁지: 승평문 계단부터 외규장각까지. 비탈(약 17 m)은 0.45 배로 낮추고 가장자리는 길 높이로 내려앉혀요."""
    from shapely.geometry import Polygon, LineString
    po = Polygon([(35, -156), (28, -168), (14, -177), (0, -190), (-8, -199), (-20, -222), (-34, -252), (-20, -274), (10, -290), (45, -297), (84, -287), (102, -262), (110, -230), (102, -197), (90, -171), (76, -153), (56, -149.5)]).union(Polygon([(76, -153), (96, -165), (107, -194), (115, -230), (107, -264), (92, -282), (80, -270), (80, -180)])).difference(LineString([(43, -120), (36.5, -148), (33, -161), (20, -168.5), (4, -174), (-7, -181), (-12, -192), (-32, -245), (-38, -257), (-52, -273)]).buffer(4.4)).buffer(-.5).buffer(.5)
    q = [(_fr(54.5, -181.5, 22)(-6.6, 6.6, -4.2, 3.6), 20.6), (_fr(80.5, -239.7, 25)(-11.6, 11.6, -6, 6.6), 27.0), (_fr(53.2, -274.5, 27)(-8.2, 8.2, -6, 6.2), 30.6), (_fr(-6.5, -243.0, 22)(-4.8, 4.8, -3.8, 4.4), 26.6), (_fr(19.9, -207.2, 21)(-15.5, 16.5, -5.5, 21.6), 22.6), (_fr(66.5, -160.5, 10)(-3.2, 3.2, -2.6, 2.9), 15.7)]
    ganghwa_site(M, po, (29.0, -222.0), 14.5, .45, q, edge=12.0)

def anglican(M, rng):
    """성공회 강화성당: 돌계단·외삼문·내삼문·성당·사제관과 층층 화단이 있는 언덕."""
    from shapely.geometry import Polygon, LineString
    from shapely.ops import unary_union
    F, O, T = _fr(123.5, 91.0, -48.2), _fr(107.5, 113.0, 31), _fr(100.0, 70.0, 100)
    po = unary_union([F(-16.6, 30.5, -13.4, 14.2), O(-11.5, 12, -10, 13.6), T(-24.0, 22.0, -9, 12.6)]).buffer(11).buffer(-10.4).difference(LineString([(192, 48), (165, 73), (123, 117.5), (109, 125.6), (98, 127), (72, 121.6), (50, 115)]).buffer(3.1)); po = max(getattr(po, "geoms", [po]), key=lambda q: q.area)
    q = [(F(-13.6, 13.2, -6.2, 6.2), 12.0), (_fr(110.2, 105.9, 41.8)(-4.6, 4.6, -2.3, 2.3), 11.6), (O(-3.9, 3.9, -2.4, 2.4), 11.0), (F(18.6, 26.0, -6.6, 7.2), 12.0)]
    ganghwa_site(M, po, (124.1, 91.0), 5.0, .55, q, edge=6.0)

def yongheung(M, rng):
    """용흥궁: 행랑채·솟을대문, 안채, 사랑채, 비각과 담."""
    F = _fr(80.0, 167.0, 14); po = F(-15.2, 21.0, -27.0, 15.5)
    ganghwa_site(M, po, (85.0, 163.0), 2.9, 1.0, [(F(-14.2, 20.2, -26, 11.3), 3.2)], edge=4.0, fade=2.5)


def dohobu(M, rng):
    """인천도호부 관아: 정문·아문·중문과 동헌·삼문과 객사. 비탈은 0.6 배로 낮추고 가장자리는 길 높이로 내려앉혀요."""
    from shapely.geometry import Polygon, box
    po = Polygon([(-19.4, 68), (-19.4, 46), (-25, 38), (-23.5, 8), (-22, -14), (-12, -21.5), (20, -24), (48, -20), (70, -13), (76, 10), (77, 40), (76.5, 68), (7, 68), (6, 73.6), (-12, 73.6), (-13, 68)]).buffer(-2).buffer(2)
    q = [(box(27.5, 40.2, 58.3, 51.0), 1.75), (box(-8.6, -13.6, 26.4, -2.8), 5.15), (box(31.6, -2.6, 56.0, 9.8), 4.0), (box(3.2, 28.6, 14.4, 35.6), 1.75), (box(38.2, 29.4, 49.4, 36.4), 1.75), (box(59.0, 19.0, 67.6, 33.8), 1.75), (box(-15.6, 10.2, 1.6, 25.6), 1.75), (box(-7.6, 67.4, 1.8, 73), .2)]
    ganghwa_site(M, po, (26.8, 20.1), .1, .6, q, edge=9.0, scene="dohobu", thin=.8)

def hyanggyo(M, rng):
    """인천향교: 홍살문에서 솔숲 길과 외삼문, 층층 축대를 올라 명륜당과 대성전까지. 비탈은 절반으로 낮춰요."""
    from shapely.geometry import Polygon, box
    po = Polygon([(-52, 59), (-33.5, 59), (-31, 40), (-29, 14), (-20.5, 2), (-19.5, -36), (-28, -47), (-50, -50), (-68, -45), (-73, -20), (-68, 6), (-57, 18), (-54, 40)]).buffer(-3).buffer(3)
    q = [(box(-47.6, -1.9, -37.6, 3.9), 4.3), (box(-58.6, -14.0, -43.2, -5.2), 9.1), (box(-40.6, -23.0, -33.2, -10.4), 9.1), (box(-64.6, -23.0, -57.4, -10.4), 9.1), (box(-41.0, -10.8, -29.8, -5.2), 9.1), (box(-29.6, -23.0, -22.8, -14.2), 9.1), (box(-34.0, -30.4, -25.2, -23.6), 10.0), (box(-55.0, -38.6, -41.4, -26.0), 10.85), (box(-40.6, -30.8, -34.2, -22.0), 10.85), (box(-62.2, -30.8, -55.8, -22.0), 10.85)]
    ganghwa_site(M, po, (-48.3, -31.5), .3, .55, q, edge=9.0, scene="dohobu", thin=.75)


def palmido(M, rng):
    """팔미도 꼭대기: 1903년 옛 등대와 돌담, 2003년 새 등대와 하늘정원, 유리 계단 건물. 둘레 숲 비탈은 지도 땅으로 내려앉혀요."""
    c, s = math.cos(math.radians(38)), math.sin(math.radians(38)); from shapely.geometry import Polygon
    po = Polygon([(u * c - v * s, u * s + v * c) for u, v in blobby(-8, 0, 41, 34, seed=4).exterior.coords[:-1]])
    crop(M, "palmido", po, (-6.3, -4.9), 31.0, warp=edge_warp(po, 15.0), fade=5.0, fade_y=1.5, small=.06, rigid=3.0, thin=.8)


def ara(M, rng):
    """정서진: 바다 둑·633 광장·노을종·계단식 광장과 연못·부두·여객터미널·아라타워·풍력발전기. 연못 물이 지도 높이에 오도록 땅을 2.95 m 올려요."""
    import shapely, sitekit
    from shapely.geometry import Polygon
    base = -2.95; Pw = lambda px, py: ((px - 702) * .5, (py - 142) * .5)
    quay = [(-303.5, 52), (-291, 49), (-158, 9), (51, -64)]; bank = [(-381, 58), (-350, 86), (-342, 70), (-322, 60)]
    po = Polygon([Pw(-60, 421.6), Pw(60, 540), Pw(300, 765), Pw(405, 868), (-120, 380), (-60, 392), (-28, 372), (-30, 340), (14, 334), (52, 312), (76, 266), (70, 214), (92, 140), (124, 92), (112, 40), (92, -20), (78, -73)] + quay[::-1] + bank[::-1] + [(-388, 66)]).buffer(0).buffer(3.2, join_style="mitre")
    ew = edge_warp(po, 9.0); W0 = Polygon(quay + [(60, -200), (-420, -200), (-420, 40)]); 
    def w(x, z, y):                                                                                        # 부두 쪽은 곧은 벽 그대로, 나머지 가장자리는 지도 땅으로 비스듬히
        d = shapely.distance(shapely.linestrings(quay + [(78, -73)]), shapely.points(x, z)); k = np.clip((14 - d) / 8, 0, 1); return np.maximum(.05, y * k + ew(x, z, y) * (1 - k))
    crop(M, "ara", po, (0, 0), base, only=None, skip=("pane",), fade=3.0, fade_y=1.4, small=(1.1, .55), thin=.62, warp=vec(w), rigid=6.0, clean=lambda c, P, C, I: P[I][:, :, 1].max(1) > -3.6)
    POND = _ara_ponds(); wt = [G("#3f7d92"), G("#4b8ba0")]
    for q in POND:
        g = Polygon(q); x0, z0, x1, z1 = g.bounds; n = 8.0
        for a in np.arange(x0, x1, n):
            for b in np.arange(z0, z1, n):
                r = g.intersection(shapely.box(a, b, a + n, b + n))
                for u in ([] if r.is_empty else shapely.constrained_delaunay_triangles(r).geoms):
                    c = list(u.exterior.coords)[:3]; k = len(M.p); M.p += [np.array([X, .12, Z]) for X, Z in c]; M.c += [mix(wt[0], wt[1], .5 + .5 * math.sin(X * .21 + Z * .13)) for X, Z in c]; M.i += [k, k + 1, k + 2] if (c[1][0] - c[0][0]) * (c[2][1] - c[0][1]) - (c[1][1] - c[0][1]) * (c[2][0] - c[0][0]) < 0 else [k, k + 2, k + 1]
    for n in ("ferry-dock", "rotor-clear", "flag0", "flag1", "flag2", "yacht0", "yacht1", "yacht2", "yacht3", "yacht4"): add_part(M, "ara", n, (0, 0), base)
    for i, (x, z, yaw) in enumerate(((-187.5, 71.6, 0.0), (-52, 66.5, .33), (-268, 203, -.75))): add_part(M, "ara", f"car{i}", (0, 0), base, pos=(x, .12, z), yaw=yaw)


def _ara_ponds():
    import re
    s = open(os.path.join(HERE, "make_walk_ara.py")).read(); ns = {}; import shapely; from shapely.geometry import Point, LineString, Polygon; from shapely.ops import unary_union
    ns.update(np=np, math=math, Point=Point, Polygon=Polygon, unary_union=unary_union); a = s.index("TO = ["); b = s.index("WATERS = "); exec(s[a:b], ns); return [list(ns[k].exterior.coords) for k in ("POND", "POND2")]


def jajang(M, rng):
    """짜장면박물관(옛 공화춘): 회색 벽돌 2층 건물. 비탈길에 선 건물이라 앞문 높이를 지도 땅에 맞추고 그 아래는 잘라요."""
    from shapely.geometry import Polygon
    from shapely import contains_xy
    b = Polygon([(17.81, 55.8), (33.92, 65.85), (20.54, 86.98), (4.44, 76.95)]); sg = next(s for s in scene_of("chinatown")[1]["extras"]["signs"] if s.get("t") == "짜장면박물관"); base = sg["at"][1] - 3.85
    def keep(c, P, C, I):
        n = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); up = np.abs(n[:, 1]) > .6 * (np.linalg.norm(n, axis=1) + 1e-9); inb = contains_xy(b.buffer(.35), c[:, 0], c[:, 2])
        return (P[I][:, :, 1].max(1) > base + .02) & ~(up & ~inb & (c[:, 1] < base + 3.0)) & (inb | (c[:, 1] > base + .4))
    crop(M, "chinatown", b.buffer(1.05, join_style="mitre"), (19.2, 71.4), base, warp=vec(lambda x, z, y: np.maximum(.0, y)), fade=0, small=.06, clean=keep)


JAYU = [(256, -92), (276, -106), (304, -110), (330, -98), (352, -78), (372, -52), (388, -26), (404, -14), (430, 3), (470, 22), (504, 41), (506, 60), (500, 82), (492, 101), (472, 97), (450, 91), (428, 78), (421, 63), (404, 62), (388, 58), (366, 44), (346, 14), (318, -1), (290, -1), (262, 14), (252, 6), (252, -40)]
def jayu(M, rng):
    """자유공원: 한미수교 100주년 기념탑에서 둥근 광장·꽃밭까지. 언덕은 0.4 배로 낮추고, 맥아더 동상(따로 있는 모형)이 설 자리는 지도 땅 높이로 평평하게 해요."""
    from shapely.geometry import Polygon, box as B_
    po = Polygon(JAYU).buffer(3).buffer(-3); base, k = 45.5, .40; ew = edge_warp(po, 10.0); hs = []
    def flat(x, z): t_ = np.clip((np.hypot(x - 482, z - 80) - 9.5) / 15, 0, 1); return t_ * t_ * (3 - 2 * t_)
    w = vec(lambda x, z, y: np.maximum(.03, ew(x, z, y * k) * flat(x, z)))
    def tree_ok(x, z, key): dx, dz = x - 482, z - 80; d = math.hypot(dx, dz); return key != "trees" or not (d < 11 or (d < 40 and (-.94 * dx + .34 * dz) / max(d, .1) > .55))      # 동상 앞을 가리는 나무는 빼요
    for q, low in ((B_(300, -80, 350, -38), 57.3), (B_(260.5, -21, 275, -3), 54.6), (Polygon([(371, 1), (386, 6), (378, 32), (361, 26)]), 46.6)): hs.append(dict(poly=q, low=low, c=(q.centroid.x, q.centroid.y), keep=True))
    crop(M, "chinatown", po, (325.0, -58.0), base, warp=w, fade=4.5, fade_y=1.6, small=(1.45, .4), houses=hs, rigid=6.0); crop_foliage(M, "chinatown", po, (325.0, -58.0), base, warp=w, thin=.6, margin=4.0, keep=tree_ok)


def jeondeung(M, rng):
    """전등사: 대조루 앞마당에서 대웅전 마당, 약사전·명부전 윗단까지. 비탈은 0.6 배로 낮추고 가장자리는 지도 땅으로 내려앉혀요."""
    a = math.radians(-15); c, s_ = math.cos(a), math.sin(a); sub = lambda u, v, d=0: (u * c - v * s_, u * s_ + v * c, d - 15); B = lambda u, v, d, w, h: _fr(*sub(u, v, d))(-w, w, -h, h)
    from shapely.geometry import Polygon
    po = Polygon([sub(u, v)[:2] for u, v in ((-54, 12), (-57, -8), (-54, -27), (-36, -28), (-12, -14), (13, -13), (26.5, -3), (28.2, 18), (17, 26.5), (9.4, 31.5), (-9.4, 31.5), (-20, 26.5), (-40, 17))]).buffer(3).buffer(-2)
    q = [(B(0, 0, 0, 8.4, 7.6), 21.2), (B(0, 26, 0, 9.4, 4.6), 19.4), (B(-13.6, 22.6, 0, 3.6, 3.6), 21.2), (B(-15.6, -2.6, 0, 6.4, 4.6), 21.2), (B(-31, -19, 6, 5.6, 4.6), 24.0), (B(-46.5, -20.5, -72, 7.6, 4.8), 24.0), (B(-44.5, 8.5, -8, 3.6, 3.6), 21.2), (B(22.6, 8.5, 90, 10.5, 5.2), 21.2)]
    ganghwa_site(M, po, (0.0, 0.0), 16.9, .6, q, edge=8.0, scene="jeondeung", thin=.75)

SITES = {"jeondeungsa": (jeondeung, "jeondeungsa/jeondeungsa-map"), "incheon-dohobu": (dohobu, "incheon-dohobu/incheon-dohobu-map"), "incheon-hyanggyo": (hyanggyo, "incheon-hyanggyo/incheon-hyanggyo-map"), "jayu-park": (jayu, "jayu-park/jayu-park-map"), "jajang-museum": (jajang, "jajang-museum/jajang-museum-map"), "ara-waterway": (ara, "ara-waterway/ara-waterway-map"), "palmido-lighthouse": (palmido, "palmido-lighthouse/palmido-lighthouse-map"), "goryeogung": (goryeogung, "goryeogung/goryeogung-map"), "ganghwa-anglican": (anglican, "ganghwa-anglican/ganghwa-anglican-map"), "yongheunggung": (yongheung, "yongheunggung/yongheunggung-map"), "sorae-port": (sorae, "sorae-port/sorae-port-map"), "paeru": (paeru, "paeru/paeru-map"), "hongyemun": (hongyemun, "hongyemun/hongyemun-map"), "jemulpo-club": (jemulpo, "jemulpo-club/jemulpo-club-map"), "dapdong": (dapdong, "dapdong/dapdong-map"), "munhaksan": (munhaksan, "munhaksan/munhaksan-map"), "camp-market": (campmarket, "camp-market/camp-market-map"), "incheon-lock": (lock, "incheon-lock/incheon-lock-map"), "gwangseongbo": (gwangseongbo, "gwangseongbo/gwangseongbo-map")}
LMAX = {"jeondeungsa": 6, "incheon-dohobu": 6, "incheon-hyanggyo": 6, "jayu-park": 9, "jajang-museum": 2.2, "ara-waterway": 10, "palmido-lighthouse": 5, "goryeogung": 7, "ganghwa-anglican": 5, "yongheunggung": 4, "dapdong": 8, "sorae-port": 16, "hongyemun": 7, "camp-market": 9, "incheon-lock": 12, "munhaksan": 7}                                                                  # 그늘을 굽기 전에 나누는 면의 가장 큰 크기(m): 넓은 터는 성기게
GROUNDED = {"jeondeungsa", "incheon-dohobu", "incheon-hyanggyo", "jayu-park", "ganghwa-anglican", "goryeogung", "yongheunggung", "gwangseongbo", "camp-market", "palmido-lighthouse", "incheon-lock"}   # 지도 땅 아래로 내려간 조각이 있으면 모형 전체가 그만큼 떠올라서, 땅 높이에서 잘라요
if __name__ == "__main__":
    if sys.argv[1:2] == ["--harvest"]: harvest(sys.argv[2]); sys.exit()
    os.environ["FOLIAGE"] = "2"; root = os.path.join(HERE, "..", "assets")
    for k in sys.argv[1:] or SITES:
        f, out = SITES[k]; m = Mesh(); f(m, np.random.default_rng(20261223)); m.p = [np.array([q[0], max(float(q[1]), 0.0), q[2]]) for q in m.p] if k in GROUNDED else m.p; os.environ.pop("GLB_BAKE_LMAX", None); LMAX.get(k) and os.environ.__setitem__("GLB_BAKE_LMAX", str(LMAX[k])); save_small(m, f"{root}/{out}.glb", k)
