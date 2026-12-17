"""한 덩어리로 저장된 걷기 장면 GLB 를 네모 칸(tile m)마다 노드 하나씩으로 다시 나눕니다. (AI 생성 아님, 2026-12-10)

장면이 메시 하나뿐이면 카메라 뒤·화면 밖 부분까지 매번 다 그리고(70만 삼각형), 길을 누를 때마다 레이캐스트가 모든 삼각형을 검사해요.
칸으로 나누면 화면 밖 칸은 three.js 가 건너뛰고(frustum culling), 걸어 보기(walk-3d.js)가 먼 칸을 숨기고, 레이캐스트도 칸의 경계 구로 먼저 걸러요.
삼각형·재질(보통/유리·물)·16비트 위치 눈금은 그대로예요. smooth_leaves를 켜면 잎의 그늘 경계만 다듬어요.

사용: python tools/retile_glb.py <장면.glb> [칸 m = 120]   → 그 자리에서 바꿔요 (이미 노드가 여럿이면 건너뜀)
      make_walk_*.py 가 저장한 뒤 retile(out) 로 불러요.
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbread import read_glb, read_triangles
from glbkit import _write_packed


def blend_leaf_shade(points, colors, normals):
    """잎의 윗면에만 지면용 그늘이 구워져 생긴 삼각형 자국을 이어요."""
    # 곡면에서만 같은 위치·법선을 공유하는 꼭짓점을 모아요. 간판·단청 등의 평면은 제외해요.
    curved = np.any(np.ptp(normals.reshape(-1, 3, 4).astype(np.int16), axis=1) > 8, axis=1)
    r, g, b = colors[:, :3].T.astype(float)
    foliage = (g > np.maximum(r, b)) | ((r > b) & (b > g))
    idx = np.flatnonzero(np.repeat(curved, 3) & foliage)
    if not len(idx): return
    keys = np.column_stack((points[idx], normals[idx, :3]))
    _, inv = np.unique(keys, axis=0, return_inverse=True)
    inv = inv.ravel()
    count = np.bincount(inv)
    for channel in range(3):
        avg = np.bincount(inv, weights=colors[idx, channel]) / count
        colors[idx, channel] = np.rint(avg[inv]).astype(np.uint8)


def retile(path, tile=120.0, *, smooth_leaves=False, tag=None):
    js, _ = read_glb(path)
    # 사람 칸 노드(-people-, glbkit.split_people)는 자기 눈금 그대로 옮겨 담고, 나머지 한 덩어리만 나눠요
    isp = lambda n: "-people-" in (n.get("name") or "")
    mains = [n for n in js["nodes"] if "mesh" in n and not isp(n)]
    if len(mains) != 1:
        print("  skip (already tiled)", path); return
    node = mains[0]
    name = node.get("name") or os.path.splitext(os.path.basename(path))[0]
    extras = js["scenes"][js.get("scene", 0)].get("extras")
    t0 = np.array(node.get("translation", [0.0, 0.0, 0.0])); s0 = float(node.get("scale", [1.0])[0])
    T, C, G, Ns, names, _, W = read_triangles(path, normals=True)
    if W is None:
        js = read_glb(path)[0]
        if any("NORMAL" in pr["attributes"] for m_ in js["meshes"] for pr in m_["primitives"]):
            print(f"  주의: {path} 는 법선이 일부 조각에만 있어 모두 버려요(면마다 평평하게 보여요)")
        W = np.zeros((len(T), 3, 3), np.int8); hasN = False
    else: hasN = True
    ppl = np.array(["-people-" in names[k] for k in Ns])
    PT, PC, PG, PN, PW = T[ppl], C[ppl], G[ppl], Ns[ppl], W[ppl]; T, C, G, W = T[~ppl], C[~ppl], G[~ppl], W[~ppl]
    if tag is not None:                                                   # 세모마다 꼬리표(바닥 무늬 방향)를 투명도 자리에 적어요
        t_ = tag(T, W); C = C.copy(); G = G & ~((t_ != 255) & (C[..., 0].mean(1) > .12 * (255 if C.dtype == np.uint8 else 1)))      # 하늘색으로 칠한 바닥은 유리가 아니에요(줄눈이 비쳐야 해요)
        C[..., 3] = np.where(G[:, None], C[..., 3], t_[:, None])
    N4 = lambda w: np.concatenate([w.reshape(-1, 3), np.zeros((len(w.reshape(-1, 3)), 1), np.int8)], 1)
    pnode = {n.get("name"): n for n in js["nodes"] if isp(n)}
    # 원래 16비트 눈금(같은 원점·같은 간격)을 그대로 써요: 꼭짓점이 한 점도 움직이지 않고, 칸 경계에 틈도 안 생겨요.
    Q = np.round((T.reshape(-1, 3) - t0) / s0).astype(np.int64); Cf = C.reshape(-1, 4); Wf = N4(W)
    assert np.abs(Q).max() <= 32767
    if hasN and smooth_leaves: blend_leaf_shade(Q, Cf, Wf)
    # 같은 자리·같은 색·같은 법선 꼭짓점은 하나로 (원래 파일처럼 인덱스로 나눠 써요)
    _, first, inv = np.unique(np.concatenate([Q, Cf.astype(np.int64), Wf.astype(np.int64)], 1), axis=0, return_index=True, return_inverse=True)
    V, Cv, Wv, tri = Q[first].astype(np.int16), Cf[first], Wf[first], inv.reshape(-1, 3)
    cen = T.mean(1)
    ix = np.floor((cen[:, 0] - cen[:, 0].min()) / tile).astype(np.int64); iz = np.floor((cen[:, 2] - cen[:, 2].min()) / tile).astype(np.int64)
    packs, nodes = [], []
    for kx, kz in sorted(set(zip(ix.tolist(), iz.tolist()))):
        s = (ix == kx) & (iz == kz)
        used, li = np.unique(tri[s].ravel(), return_inverse=True); lt = li.reshape(-1, 3); g = G[s]
        groups = [x for x in (lt[~g], lt[g]) if len(x)]
        mats = [0, 1] if len(groups) == 2 else ([1] if g.all() else [0])
        packs.append((V[used], Cv[used], groups, mats, t0, s0, None, Wv[used] if hasN else None))
        nodes.append({"name": f"{name}-{kx}_{kz}", "mesh": len(packs) - 1, "translation": t0.tolist(), "scale": [s0] * 3})
    for k in sorted(set(PN.tolist())):                                    # 사람 칸: 같은 눈금으로 다시 담기만
        nd = pnode[names[k]]; tp = np.array(nd.get("translation", [0.0, 0.0, 0.0])); sp = float(nd.get("scale", [1.0])[0])
        s = PN == k; Qp = np.round((PT[s].reshape(-1, 3) - tp) / sp).astype(np.int64); Cp = PC[s].reshape(-1, 4); Wp = N4(PW[s])
        assert np.abs(Qp).max() <= 32767
        _, first, inv = np.unique(np.concatenate([Qp, Cp.astype(np.int64), Wp.astype(np.int64)], 1), axis=0, return_index=True, return_inverse=True)
        lt = inv.reshape(-1, 3); g = PG[s]; groups = [x for x in (lt[~g], lt[g]) if len(x)]
        mats = [0, 1] if len(groups) == 2 else ([1] if g.all() else [0])
        packs.append((Qp[first].astype(np.int16), Cp[first], groups, mats, tp, sp, None, Wp[first] if hasN else None))
        nodes.append({"name": names[k], "mesh": len(packs) - 1, "translation": tp.tolist(), "scale": [sp] * 3})
    print(f"retile {path}: {len(T)} tris -> {len(packs)} tiles of {tile} m")
    _write_packed(path, name, packs, nodes, list(range(len(nodes))), extras)


if __name__ == "__main__":
    retile(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 120.0)
