"""코드로 만든 랜드마크 모델을 저장하기 전에 손질합니다. (AI 생성 아님)

1) 큰 삼각형 나누기: 넓은 바닥·지붕에도 음영이 부드럽게 번지도록 긴 변을 잘게 나눕니다.
2) 그늘 굽기(ambient occlusion): 꼭짓점마다 하늘이 얼마나 보이는지 재서 색을 어둡게 합니다.
   건물 아래·벽과 땅이 만나는 곳·처마 밑·안뜰이 자연스럽게 어두워져 입체감이 살아납니다.
   방법: 여러 방향(하늘 반구)에서 모델을 내려다본 '깊이 지도'를 만들고(표면에 점을 촘촘히 뿌려 찍음),
   꼭짓점보다 빛 쪽에 무언가 있으면 그 방향은 가려진 것으로 셉니다. 땅 아래 방향은 늘 가려진 것으로 봅니다.
3) 유리·물 나누기: 하늘빛 색 면은 반짝이는 재질(유리·물)로 따로 묶습니다.

glbkit.save_small / Mesh.save 가 저장 직전에 부릅니다. 끄려면 환경변수 GLB_BAKE=0.
"""
import os
import numpy as np

BAKE_VERSION = "5-tag-all"                 # 굽는 방법이 바뀌면 올려요(glbkit 캐시가 옛 결과를 쓰지 않게)

def _fib_dirs(n):
    """하늘 반구에 고르게 퍼진 방향 n 개 (y > 0)."""
    k = np.arange(n) + 0.5
    y = k / n                                   # 0..1 (반구에 고르게)
    r = np.sqrt(1 - y * y); a = k * np.pi * (3 - np.sqrt(5))
    return np.stack([r * np.cos(a), y, r * np.sin(a)], 1)

def subdivide(T, C, lmax, max_tris, N=None):
    """T=(n,3,3) 삼각형, C=(n,3,3) 꼭짓점 색, N=(n,3,3) 모서리 법선(있으면 같이 나눠요). 가장 긴 변이 lmax 보다 긴 삼각형을 네 개로 나눕니다."""
    for _ in range(8):
        e = np.stack([np.linalg.norm(T[:, 1] - T[:, 0], axis=1), np.linalg.norm(T[:, 2] - T[:, 1], axis=1),
                      np.linalg.norm(T[:, 0] - T[:, 2], axis=1)], 1).max(1)
        big = e > lmax
        room = (max_tris - len(T)) // 3
        if not big.any() or room <= 0: break
        if big.sum() > room:                                       # 예산이 모자라면 가장 큰 삼각형부터 나눕니다
            keep = np.argsort(-np.where(big, e, -1))[:room]; big = np.zeros(len(T), bool); big[keep] = True
        A, B, Cc = T[big, 0], T[big, 1], T[big, 2]; ca, cb, cc = C[big, 0], C[big, 1], C[big, 2]
        ab, bc, ca_ = (A + B) / 2, (B + Cc) / 2, (Cc + A) / 2
        kab, kbc, kca = (ca + cb) / 2, (cb + cc) / 2, (cc + ca) / 2
        NT = np.concatenate([np.stack([A, ab, ca_], 1), np.stack([ab, B, bc], 1), np.stack([ca_, bc, Cc], 1), np.stack([ab, bc, ca_], 1)])
        NC = np.concatenate([np.stack([ca, kab, kca], 1), np.stack([kab, cb, kbc], 1), np.stack([kca, kbc, cc], 1), np.stack([kab, kbc, kca], 1)])
        T = np.concatenate([T[~big], NT]); C = np.concatenate([C[~big], NC])
        if N is not None:
            na, nb, nc = N[big, 0], N[big, 1], N[big, 2]; u = lambda v: v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-12)
            nab, nbc, nca = u(na + nb), u(nb + nc), u(nc + na)
            NN = np.concatenate([np.stack([na, nab, nca], 1), np.stack([nab, nb, nbc], 1), np.stack([nca, nbc, nc], 1), np.stack([nab, nbc, nca], 1)])
            N = np.concatenate([N[~big], NN])
    return (T, C) if N is None else (T, C, N)

def occlusion(T, ndirs=120, max_points=2_600_000, res_max=1600, seed=7):
    """꼭짓점(삼각형 모서리)마다 0(완전히 가림)~1(하늘이 다 보임) 값을 돌려줍니다. 모양 (n, 3)."""
    max_points = int(os.environ.get("GLB_AO_POINTS", max_points))
    rng = np.random.default_rng(seed)
    n = len(T)
    e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    cr = np.cross(e1, e2); area = np.linalg.norm(cr, axis=1) / 2
    N = cr / np.maximum(2 * area, 1e-12)[:, None]
    lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0); ext = float((hi - lo).max())
    # 점 간격(=깊이 지도 한 칸). 점 수가 너무 많아지지 않게 조절합니다.
    pix = max(ext / res_max, 0.12)
    while True:
        cnt = np.ceil(area / (pix * pix * 0.35)).astype(np.int64)
        if cnt.sum() <= max_points: break
        pix *= 1.15
    tid = np.repeat(np.arange(n), cnt)
    u, v = rng.random(len(tid)), rng.random(len(tid)); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]
    S = (T[tid, 0] + e1[tid] * u[:, None] + e2[tid] * v[:, None]).astype(np.float64)
    S = np.concatenate([S, T.reshape(-1, 3)])                       # 꼭짓점 자체도 찍어 둡니다
    Q = T.reshape(-1, 3); NQ = np.repeat(N, 3, axis=0)
    dirs = _fib_dirs(ndirs)
    ap, an, wpS, wnS = (np.zeros(len(Q), np.float32) for _ in range(4))   # 방향마다 바로 더해 두어 메모리를 아껴요(큰 장면은 방향 표만 1 GB 가 넘었어요)
    bias = 2.2 * pix
    for k, d in enumerate(dirs):
        a = np.cross(d, [0.0, 1.0, 0.0] if abs(d[1]) < 0.9 else [1.0, 0.0, 0.0]); a /= np.linalg.norm(a); b = np.cross(d, a)
        su, sv, sd = S @ a, S @ b, S @ d
        u0, v0 = su.min() - 2 * pix, sv.min() - 2 * pix
        W = int((su.max() - u0) / pix) + 3; H = int((sv.max() - v0) / pix) + 3
        iu = ((su - u0) / pix).astype(np.int64); iv = ((sv - v0) / pix).astype(np.int64)
        depth = np.full(W * H, -np.inf); np.maximum.at(depth, iv * W + iu, sd)
        depth = depth.reshape(H, W)
        # 점 사이 빈틈을 메우려고 한 칸씩 넓힙니다(더 높은 쪽으로).
        dd = depth.copy()
        dd[1:] = np.maximum(dd[1:], depth[:-1]); dd[:-1] = np.maximum(dd[:-1], depth[1:])
        d2 = dd.copy(); d2[:, 1:] = np.maximum(d2[:, 1:], dd[:, :-1]); d2[:, :-1] = np.maximum(d2[:, :-1], dd[:, 1:])
        qu, qv, qd = Q @ a, Q @ b, Q @ d
        ju = np.clip(((qu - u0) / pix).astype(np.int64), 0, W - 1); jv = np.clip(((qv - v0) / pix).astype(np.int64), 0, H - 1)
        # 표면이 빛과 비스듬할수록 이웃 점의 깊이 차이가 커지므로 기울기만큼 여유를 더 줍니다.
        dot = NQ @ d; cosn = np.abs(dot); slope = np.sqrt(np.maximum(1 - cosn * cosn, 0)) / np.maximum(cosn, 0.15)
        see = (d2[jv, ju] <= qd + bias * (1 + 1.5 * slope)).astype(np.float32); dot = dot.astype(np.float32); wp, wn = np.maximum(dot, 0), np.maximum(-dot, 0)
        wpS += wp; wnS += wn; wp *= see; wn *= see; ap += wp; an += wn
    # 앞·뒤 두 면 중 더 트인 쪽을 보이는 면으로 봅니다(양면 재질이라 감은 방향을 믿을 수 없음).
    ao_pos, ao_neg = (ap / np.maximum(wpS, 1e-6)).astype(float), (an / np.maximum(wnS, 1e-6)).astype(float)
    # 아래를 보는 면(처마 밑 등)은 땅 쪽이 늘 가려져 있으니 반만 셉니다.
    down = (NQ[:, 1] < -0.3)
    ao = np.maximum(ao_pos, ao_neg)
    ao[down] *= 0.75
    return ao.reshape(n, 3), pix

def glossy_mask(C):
    """삼각형 색(n,3, sRGB 0~1)으로 유리·물처럼 반짝일 면을 고릅니다: 하늘빛·물빛(파랑~청록, 너무 진하지 않은 색)."""
    r, g, b = C[:, 0], C[:, 1], C[:, 2]
    mx, mn = C.max(1), C.min(1); sat = (mx - mn) / np.maximum(mx, 1e-6)
    hue_ok = (b >= r + 0.06) & (b >= g - 0.06)
    return hue_ok & (mx > 0.38) & (sat > 0.1) & (sat < 0.72)

def bake(P, I, Ccols, name="model", N=None, tags_out=None):
    """P(점), I(인덱스), Ccols(점마다 sRGB 색) → (삼각형 모서리 점, 모서리 색(sRGB), 반짝이 삼각형 표시).
    N=(삼각형 수, 3, 3) 모서리 법선을 주면 잘게 나눈 삼각형까지 이어 받아 네 번째 값으로 돌려줘요.
    tags_out=빈 사전이면 "tags" 에 삼각형마다 재질 번호(glbkit.tagged, 없으면 255)를 담아요."""
    from glbkit import tags_of
    T = np.asarray(P, float)[np.asarray(I).reshape(-1, 3)]
    C = np.clip(np.asarray(Ccols, float), 0, 1)[np.asarray(I).reshape(-1, 3)][..., :3]
    if tags_out is not None: tags_out["tags"] = tags_of(C[:, 0])
    if os.environ.get("GLB_BAKE", "1") == "0":
        return (T, C, glossy_mask(C.mean(1))) + ((np.asarray(N, float),) if N is not None else ())
    n0 = len(T)
    ext = float(np.ptp(T.reshape(-1, 3)[:, [0, 2]], axis=0).max())
    lmax = float(os.environ.get("GLB_BAKE_LMAX", 0)) or max(2.2, ext / 80)        # 칸 나눠 저장할 때(save_tiles)는 전체 크기 기준으로 정해 줘요
    grow, extra = (1.3, 300) if os.environ.get("GLB_BAKE_LMAX") else (1.8, 6000)
    aside = None                                                         # 지도 모형(FOLIAGE=2)의 흩어지는 가장자리(번호 붙은 면)는 나누지 않고 그대로 둬요(나누면 색을 섞다가 번호가 사라져요)
    if tags_out is not None and os.environ.get("FOLIAGE") == "2":
        q = tags_out["tags"] != 255
        if q.any(): NN = None if N is None else np.asarray(N, float); aside = (T[q], C[q], None if NN is None else NN[q], tags_out["tags"][q]); T, C = T[~q], C[~q]; N = None if NN is None else NN[~q]
    tri_tag = tags_of(C).min(1) if tags_out is not None else None                 # 면마다 재질 번호 하나. 꼭짓점마다 색(번호)이 다른 면을 나누면 색이 섞여 번호가 사라지니, 넷째 자리에 실어 함께 나눠요
    Cx = C if tri_tag is None else np.concatenate([C, np.repeat(np.repeat(tri_tag[:, None, None].astype(float), 3, 1), 1, 2)], 2)
    sd = subdivide(T, Cx, lmax=lmax, max_tris=int(n0 * grow) + extra, N=None if N is None else np.asarray(N, float))
    T, C = sd[:2]; N = sd[2] if N is not None else None
    if tri_tag is not None: tri_tag = np.round(C[:, 0, 3]).astype(np.uint8); C = C[..., :3]
    if aside is not None: T, C = np.concatenate([T, aside[0]]), np.concatenate([C, aside[1]]); N = None if N is None else np.concatenate([N, aside[2]])
    if tags_out is not None: tags_out["tags"] = np.concatenate([np.full(len(T) - len(aside[0]), 255, np.uint8), aside[3]]) if aside is not None else tri_tag              # 잘게 나눈 뒤 다시 읽어요(한 면 안에서는 색이 같아 번호도 그대로)
    ao, pix = occlusion(T)
    # 같은 자리·같은 색 꼭짓점은 그늘 값도 평균을 내서 맞춥니다(그래야 저장할 때 하나로 묶임).
    key = np.concatenate([np.round(T.reshape(-1, 3) / max(pix * 0.25, 1e-3)), np.round(C.reshape(-1, 3) * 255)], 1)
    _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.reshape(-1)
    sums = np.bincount(inv, ao.reshape(-1)); cnts = np.bincount(inv)
    ao = (sums / cnts)[inv].reshape(-1, 3)
    gl = glossy_mask(C.mean(1))                                         # 그늘을 넣기 전 색으로 고릅니다
    shade = 0.3 + 0.7 * np.clip(ao, 0, 1) ** 1.5                          # 완전히 가려도 너무 까맣지 않게
    # 꼭짓점마다 색이 다른 면(잎 덩이·줄기 — 이미 위는 밝고 아래는 그늘색)은 그늘을 옅게: 큰 삼각형마다 그늘이 세모 무늬로 찍히지 않게 (2026-12-12)
    soft = np.ptp(C, axis=1).max(1) > 1e-3
    shade[soft] = 0.72 + 0.28 * np.clip(ao[soft], 0, 1)
    # 평평한 땅(잔디·길): 나무 밑 그늘이 삼각형 모양 그대로 진하게 찍히면 '파인 구덩이'처럼 보여요.
    # 그래서 땅에서는 그늘을 둘레 약 5 m 로 고르게 번지게 하고, 덜 진하게 넣어요.
    e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; nn = np.cross(e1, e2)
    flat = np.abs(nn[:, 1]) > 0.85 * np.maximum(np.linalg.norm(nn, axis=1), 1e-12)
    if flat.any():
        V = T[flat].reshape(-1, 3); A = np.clip(ao[flat].reshape(-1), 0, 1); cs = 1.6
        ix = np.floor(V[:, 0] / cs).astype(np.int64); iz = np.floor(V[:, 2] / cs).astype(np.int64)
        kk = ix * 1_000_003 + iz; uk, inv2 = np.unique(kk, return_inverse=True)
        ssum = np.bincount(inv2, A); scnt = np.bincount(inv2).astype(float)
        tot, totn = np.zeros(len(A)), np.zeros(len(A))
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                q = (ix + dx) * 1_000_003 + (iz + dz); j = np.searchsorted(uk, q); j = np.clip(j, 0, len(uk) - 1); ok = uk[j] == q
                tot[ok] += ssum[j[ok]]; totn[ok] += scnt[j[ok]]
        As = tot / np.maximum(totn, 1)
        shade[flat] = (0.52 + 0.48 * As ** 1.3).reshape(-1, 3)
    fl_ = float(os.environ.get("GLB_AO_FLOOR", 0) or 0); shade = fl_ + (1 - fl_) * shade   # 건물 안: 천장 아래 전체가 시커메지지 않게 구석만 어둡게
    C = (C ** 2.2 * shade[..., None]) ** (1 / 2.2)
    if os.environ.get("GLB_AO_DEBUG"): C = np.repeat(ao[..., None], 3, -1)
    print(f"  bake {name}: tris {n0} -> {len(T)}, ao mean {ao.mean():.2f}, pix {pix:.2f} m, glossy {gl.sum()}")
    return (T, C, gl) if N is None else (T, C, gl, N)
