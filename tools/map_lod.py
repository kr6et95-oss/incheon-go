"""지도에서 멀리 볼 때 쓰는 가벼운 모형(LOD)을 만듭니다. (AI 생성 아님, 2026-12-10)

코드로 만든 큰 모형(센트럴파크 127만 꼭짓점 등)은 지도 전체 화면에서 1~2 픽셀짜리 나무·벤치·사람까지 다 그려서
태블릿이 느려져요. 이 도구는 다 만든 GLB(와 움직이는 조각 GLB)를 읽어 한 파일로 합치고, 꼭짓점을 칸(cell m)마다 묶어 줄입니다.
  - 칸 안의 꼭짓점은 면들의 평면에 가장 가까운 한 점으로 모아요(quadric 오차 최소 — 바닥은 평평하게, 모서리는 반듯하게).
  - 색이 다른 꼭짓점은 따로 남겨요(잔디·길·물 경계가 번지지 않게). 같은 칸·같은 색이면 색을 평균해요(굽힌 그늘 포함).
  - 칸보다 작은 것(사람·벤치·가로등 기둥)은 납작해져 사라져요 — 지도에서 1 픽셀보다 작은 것들이에요.
  - 움직이는 조각(배·분수)은 제자리에 붙여 합쳐요(지도는 어차피 움직이지 않게 그려요). 그리는 횟수가 수백 번에서 수십 번으로 줄어요.
게임(landmarks-3d.js)은 model.map 이 있으면 지도에서 멀리 볼 때 이 파일을, 가까이(줌 17 이상, landmarks-3d.js DETAIL_ZOOM) 다가가면 원래 모형을 그려요.
걸어 보기는 늘 원래 모형을 써요.

사용: python tools/map_lod.py <out.glb> <cell m> <in.glb> [movers.glb ...]
  예: python tools/map_lod.py assets/central-park/central-park-map.glb 0.5 assets/central-park/central-park.glb assets/central-park/central-park-movers.glb
모형 만드는 스크립트(make_central_park.py 등)는 저장한 뒤 write_map_lod(out) 로 같은 폴더에 <이름>-map.glb 를 새로 만들어요.
다시 만들면 data/world.js 의 model.map 주소 ?v= 도 올려 주세요(브라우저가 예전 파일을 쓰지 않게).
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbread import read_triangles
from glbkit import _write_packed


def simplify(T, C, G, L, cell):
    """T=(n,3,3) 삼각형, C=(n,3,4) 색 uint8, G=(n,) 유리 여부, L=(n,) 층(서로 섞지 않을 묶음).
    cell: 칸 크기 m (숫자 하나, 또는 삼각형마다 (n,)). → (꼭짓점 위치, 색, 삼각형, 유리 여부)"""
    n = len(T); P = T.reshape(-1, 3)
    # 칸 번호(층 포함)를 정수 하나로
    cs = np.repeat(np.broadcast_to(np.asarray(cell, float), (n,)), 3)[:, None]
    q = np.floor(P / cs).astype(np.int64); q -= q.min(0)
    assert q.max() < (1 << 20)
    key = (np.repeat(L, 3).astype(np.int64) << 60) | (q[:, 0] << 40) | (q[:, 1] << 20) | q[:, 2]
    cells, cid = np.unique(key, return_inverse=True); cid = cid.reshape(-1); K = len(cells)
    # 면 평면의 quadric 을 꼭짓점이 든 칸에 더해요 (넓이 가중)
    nrm = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a2 = np.linalg.norm(nrm, axis=1)
    ok = a2 > 1e-12; u = np.zeros_like(nrm); u[ok] = nrm[ok] / a2[ok, None]; w = a2 / 2
    d = -(u * T[:, 0]).sum(1)
    A6 = np.stack([u[:, 0] * u[:, 0], u[:, 0] * u[:, 1], u[:, 0] * u[:, 2], u[:, 1] * u[:, 1], u[:, 1] * u[:, 2], u[:, 2] * u[:, 2]], 1) * w[:, None]
    B3 = u * (d * w)[:, None]
    QA = np.zeros((K, 6)); QB = np.zeros((K, 3))
    for k in range(3):
        np.add.at(QA, cid[k::3], A6); np.add.at(QB, cid[k::3], B3)
    cnt = np.bincount(cid, minlength=K).astype(float)
    mean = np.stack([np.bincount(cid, P[:, j], K) for j in range(3)], 1) / cnt[:, None]
    lo = np.full((K, 3), np.inf); hi = np.full((K, 3), -np.inf)
    np.minimum.at(lo, cid, P); np.maximum.at(hi, cid, P)
    M = np.zeros((K, 3, 3)); idx = [(0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2)]
    for j, (r, c) in enumerate(idx): M[:, r, c] = M[:, c, r] = QA[:, j]
    lam = 0.02 * (QA[:, 0] + QA[:, 3] + QA[:, 5]) / 3 + 1e-9                         # 평면이 하나뿐인 방향은 평균 쪽으로
    M += lam[:, None, None] * np.eye(3)
    rhs = -QB + lam[:, None] * mean
    X = np.linalg.solve(M, rhs[..., None])[..., 0]
    X = np.clip(X, lo, hi)                                                         # 칸 안 꼭짓점들의 상자를 넘지 않게
    # 삼각형: 세 꼭짓점이 서로 다른 칸이어야 남아요
    tc = cid.reshape(-1, 3)
    keep = (tc[:, 0] != tc[:, 1]) & (tc[:, 1] != tc[:, 2]) & (tc[:, 0] != tc[:, 2])
    # 같은 세 칸·같은 재질 삼각형은 하나만 (양면 재질이라 뒤집힌 것도 같은 것)
    st = np.sort(tc, 1); dk = np.concatenate([st, G[:, None].astype(np.int64)], 1)
    _, first = np.unique(dk[keep], axis=0, return_index=True)
    sel = np.nonzero(keep)[0][np.sort(first)]
    # 꼭짓점: (칸, 유리 여부, 색 묶음) 마다 하나. 색 묶음은 sRGB 로 16단계.
    Cc = C.reshape(-1, 4).astype(np.int64)
    srgb = np.round((Cc[:, :3] / 255.0) ** (1 / 2.2) * 15).astype(np.int64)
    vkey = (cid << 13) | (np.repeat(G, 3).astype(np.int64) << 12) | (srgb[:, 0] << 8) | (srgb[:, 1] << 4) | srgb[:, 2]
    corner = (sel[:, None] * 3 + np.arange(3)).reshape(-1)
    uv, vinv = np.unique(vkey[corner], return_inverse=True); vinv = vinv.reshape(-1)
    V = len(uv)
    col = np.stack([np.bincount(vinv, Cc[corner, j], V) for j in range(4)], 1) / np.bincount(vinv, minlength=V)[:, None]
    pos = X[(uv >> 13)]
    col = np.round(col).astype(np.uint8); tri = vinv.reshape(-1, 3); gsel = G[sel]
    # 가늘고 긴 것(놀이공원 드롭 타워·철길 기둥·가로등)은 칸으로 묶으면 납작해져 사라져요. 지도에서도 선으로 보이니,
    # 묶어서 없어질 삼각형 가운데 가장 긴 변이 칸의 4배(0.5 m 칸이면 2 m) 이상인 것은 원래 모양 그대로 남겨요(드롭 타워 철골도 남아요).
    emax = np.stack([np.linalg.norm(T[:, 1] - T[:, 0], axis=1), np.linalg.norm(T[:, 2] - T[:, 1], axis=1), np.linalg.norm(T[:, 0] - T[:, 2], axis=1)], 1).max(1)
    rescue = np.nonzero(~keep & (emax >= 4 * cs[::3, 0]) & ok)[0]
    if len(rescue):
        RP = T[rescue].reshape(-1, 3); RC = C[rescue].reshape(-1, 4)
        rk = np.concatenate([np.round(RP * 1000).astype(np.int64), RC.astype(np.int64)], 1)
        _, rf, ri = np.unique(rk, axis=0, return_index=True, return_inverse=True)
        pos = np.concatenate([pos, RP[rf]]); col = np.concatenate([col, RC[rf]])
        tri = np.concatenate([tri, ri.reshape(-1, 3) + V]); gsel = np.concatenate([gsel, G[rescue]])
    return pos, col, tri, gsel


def pack(P, Cb, tri, glass, CN=None):
    """CN=(삼각형 수, 3, 3) 모서리 법선을 주면 같이 담아요(자세한 모형처럼 둥근 곳이 매끈해서, 지도를 당겨 모형이 바뀌어도 음영이 튀지 않게)."""
    if CN is None:
        used, inv = np.unique(tri.ravel(), return_inverse=True); P = P[used]; Cb = Cb[used]; tri = inv.reshape(-1, 3)
    lo, hi = P[tri].reshape(-1, 3).min(0), P[tri].reshape(-1, 3).max(0); c = (lo + hi) / 2; step = max((hi - lo).max() / 2, 1e-6) / 32767
    Nu = None
    if CN is None:
        Q = np.round((P - c) / step).astype(np.int16)
    else:
        Qc = np.round((P[tri].reshape(-1, 3) - c) / step).astype(np.int16); Cc = Cb[tri].reshape(-1, Cb.shape[1])
        Nc = np.concatenate([np.round(CN.reshape(-1, 3) * 127).astype(np.int8), np.zeros((len(Qc), 1), np.int8)], 1)
        key = np.concatenate([Qc.astype(np.int64) + 32768, Cc.view(np.uint32).astype(np.int64).reshape(len(Qc), -1), Nc.view(np.uint32).astype(np.int64)], 1)
        _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
        Q, Cb, Nu, tri = Qc[first], Cc[first], Nc[first], inv.reshape(-1, 3)
    groups = [g for g in (tri[~glass], tri[glass]) if len(g)]
    mats = [0, 1] if len(groups) == 2 else ([1] if glass.all() else [0])
    return Q, Cb, groups, mats, c, step, hi - lo, Nu


def write_map_lod(path, extra=(), cell=0.5):
    """path(와 extra: 움직이는 조각 GLB 들)로 같은 폴더에 <이름>-map.glb 를 만들어요."""
    stem, ext = os.path.splitext(path)
    build(stem + "-map" + ext, cell, [path, *extra])


def build(out, cell, ins):
    Ts, Cs, Gs, Ls = [], [], [], []
    for k, path in enumerate(ins):
        T, C, G, N, names, _ = read_triangles(path)
        props = np.array(["-props-" in nm for nm in names], bool)[N]
        Ts.append(T); Cs.append(C); Gs.append(G); Ls.append(np.where(props, 1, 0) + 2 * k)   # 층: 파일마다, 그리고 땅/작은 꾸밈
        print(path, "tris", len(T))
    T, C, G, L = np.concatenate(Ts), np.concatenate(Cs), np.concatenate(Gs), np.concatenate(Ls)
    pmin, pmax = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
    # 작은 꾸밈(나무·가로등·사람 칸)과 움직이는 조각은 칸을 1.6배로: 지도에서 몇 픽셀짜리라 더 줄여도 모양이 같아요. 땅·건물은 그대로.
    if not len(T): raise SystemExit(f"{ins}: 삼각형이 없어요")
    P, Cb, tri, glass = simplify(T, C, G, L, np.where(L % 2 == 1, cell * 1.6, cell) * np.where(L >= 2, 1.6, 1.0))
    # 400 m 칸으로 나눠 저장: 멀리서 볼 때 쓰는 모형이라 그리는 횟수를 적게(칸이 작으면 화면 밖 칸을 더 건너뛰지만 횟수가 늘어요). 16비트 위치 눈금은 6 mm.
    if not len(tri): raise SystemExit(f"{out}: 줄이고 나니 남은 삼각형이 없어요 (cell 을 줄여 보세요)")
    from glbkit import corner_normals, CREASE_DEG
    CN = corner_normals(P[tri]) if CREASE_DEG > 0 else None
    tile = 400.0; cen = P[tri].mean(1)
    ix = np.floor((cen[:, 0] - cen[:, 0].min()) / tile).astype(np.int64); iz = np.floor((cen[:, 2] - cen[:, 2].min()) / tile).astype(np.int64)
    name = os.path.splitext(os.path.basename(out))[0]
    packs, nodes = [], []
    for kx, kz in sorted(set(zip(ix.tolist(), iz.tolist()))):
        s = (ix == kx) & (iz == kz)
        pk = pack(P, Cb, tri[s], glass[s], None if CN is None else CN[s]); packs.append(pk)
        nodes.append({"name": f"{name}-{kx}_{kz}", "mesh": len(packs) - 1, "translation": pk[4].tolist(), "scale": [pk[5]] * 3})
    nv = sum(len(pk[0]) for pk in packs); nt = sum(sum(len(g) for g in pk[2]) for pk in packs)
    print(f"in tris {len(T)} -> out tris {nt}, verts {nv}, tiles {len(packs)}")
    # 원래 모형의 높이 범위: 게임이 원래 모형과 똑같은 높이에 세우도록 (landmarks-3d.js prepareModel)
    extras = {"lod": {"cell": cell, "minY": float(pmin[1]), "maxY": float(pmax[1]), "from": [os.path.basename(p) for p in ins]}}
    _write_packed(out, name, packs, nodes, list(range(len(nodes))), extras)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    build(sys.argv[1], float(sys.argv[2]), sys.argv[3:])
