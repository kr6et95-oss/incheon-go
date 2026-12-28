"""옛 모형에 굳어 있던 사람 찾기: 손을 들고 꼼짝 않는 사람을 통째로 걷어 내고, 그 자리에는 걷는 사람(데이터의 lines)을 세워요.
살빛 비율로 머리와 손을 찾고, 머리에 이어 붙은 조각(몸·옷·가방·모자)을 모두 모아요."""
import numpy as np
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
from scipy.spatial import cKDTree
L = lambda h: np.array([(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)])
RT = np.array([(s[1] / s[0], s[2] / s[0]) for s in map(L, ("#f1c9a5", "#e8b88f", "#d9a27a"))])
def link(n, E): return connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(n, n)))[1]
def find(P, C):
    """(머리 x, 머리 가운데 높이, z) 목록"""
    C = np.asarray(C).astype(float)[:, :, :3]; c = P.mean(1); e = np.linalg.norm(P - np.roll(P, 1, 1), axis=2).max(1); g = C.mean(1); r = np.maximum(g[:, 0], 1); R = np.c_[g[:, 1] / r, g[:, 2] / r]
    q = np.flatnonzero((np.abs(R[:, None] - RT[None]).max(2).min(1) < .03) & (r > 40) & (e < .12))
    if not len(q): return []
    hd, hn = [], []
    for gap in (.09, .045):                                                   # 나란히 붙어 선 둘은 좁게 이어야 머리가 둘로 나뉘어요
        l = link(len(q), cKDTree(c[q]).query_pairs(gap, output_type="ndarray"))
        for k in range(l.max() + 1):
            i = q[l == k]
            if len(i) < 40: continue
            a, b = P[i].min((0, 1)), P[i].max((0, 1)); h = b - a; m = (a + b) / 2
            if .27 < h[0] < .46 and .27 < h[2] < .46 and h[1] < .45: hd.append(m)
            elif max(h) < .22: hn.append(m)
            elif gap > .05 and h[1] < .6 and .46 < max(h[0], h[2]) < 1.4 and min(h[0], h[2]) > .25:      # 이어 붙은 두 머리: 긴 쪽을 둘로
                w = 0 if h[0] > h[2] else 2; n = 2 if h[w] < .95 else 3; e = np.linspace(a[w], b[w], n + 1)
                for u, v in zip(e, e[1:]): t = P[i[(c[i][:, w] >= u) & (c[i][:, w] <= v)]]; len(t) > 40 and hd.append((t.min((0, 1)) + t.max((0, 1))) / 2)
    hn = np.array(hn).reshape(-1, 3); out = []
    for v in sorted(hd, key=lambda v: v[1]):
        if any(np.hypot(v[0] - w[0], v[2] - w[2]) < .2 and abs(v[1] - w[1]) < 1 for w in out): continue
        if ((np.hypot(hn[:, 0] - v[0], hn[:, 2] - v[2]) < .5) & (hn[:, 1] < v[1] + .3) & (hn[:, 1] > v[1] - 1.2)).any(): out.append(v)
    return out
def body(P, v, R=.62):
    """머리 v 의 사람을 이루는 세모 번호: 머리에서 시작해 맞닿은 작은 조각을 모아요(바닥·벽처럼 큰 조각은 빼요)"""
    c = P.mean(1); q = np.flatnonzero((np.hypot(c[:, 0] - v[0], c[:, 2] - v[2]) < R + .3) & (c[:, 1] > v[1] - 1.75) & (c[:, 1] < v[1] + .75)); T = P[q]; V, inv = np.unique(np.round(T.reshape(-1, 3), 3), axis=0, return_inverse=True); inv = inv.reshape(-1, 3)
    l = link(len(V), np.r_[inv[:, :2], inv[:, 1:]])[inv[:, 0]]; part = {}
    for k in np.unique(l):
        t = T[l == k]; a, b = t.min((0, 1)), t.max((0, 1)); h = b - a
        if max(h[0], h[2]) > 1.05 or h[1] > 1.75 or h[1] < .012 or max(abs(a[0] - v[0]), abs(b[0] - v[0]), abs(a[2] - v[2]), abs(b[2] - v[2])) > R: continue
        part[k] = (a, b, t.reshape(-1, 3))
    have = [k for k, (a, b, _) in part.items() if (a < v + .05).all() and (b > v - .05).all()]; todo = set(part) - set(have); i = 0
    while i < len(have):
        a, b, t = part[have[i]]; tr = cKDTree(t); i += 1
        for k in list(todo):
            a2, b2, t2 = part[k]
            if (np.maximum(a - b2, a2 - b) < .03).all() and (((a2 >= a - .03) & (b2 <= b + .03)).all() or tr.query(t2)[0].min() < .07 or np.hypot(*((a2 + b2) / 2 - v)[[0, 2]]) < .24): have.append(k); todo.discard(k)
    top = [k for k in np.unique(l) if k not in have for t in [T[l == k]] for a, b in [(t.min((0, 1)), t.max((0, 1)))] if max(b[0] - a[0], b[2] - a[2]) < .6 and np.hypot(*((a + b) / 2 - v)[[0, 2]]) < .32 and a[1] > v[1] - .2 and b[1] < v[1] + .75]      # 정수리·모자 꼭대기처럼 얇아서 빠졌던 조각(사람을 걷고 나면 공중에 검은 접시로 남았어요)
    return q[np.isin(l, have + top)], [part[k][:2] for k in have]
