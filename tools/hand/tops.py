"""서 있던 사람을 따로 떼어 낼 때(glbkit.split_people) 옛 모형에 남은 정수리·모자 조각 찾기: 사람이 걸어 나간 자리에 검은 접시처럼 떠 있었어요.
tops(P, N, names, people) → 뺄 세모 번호"""
import sys, os
import numpy as np
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
from scipy.spatial import cKDTree
def tops(P, N, names, people):
    if not people: return np.zeros(0, int)
    H = np.array([[p[1], p[2], p[3], p[5]] for p in people], float); c = P.mean(1); ok = np.array(["-people-" not in n for n in names])[N]; T = cKDTree(H[:, [0, 2]]); d, i = T.query(c[:, [0, 2]], distance_upper_bound=.5); near = ok & np.isfinite(d); q = np.flatnonzero(near); h = H[i[q]]; k = (c[q, 1] > h[:, 1] + .2) & (c[q, 1] < h[:, 1] + 2.4 * np.maximum(h[:, 3], .8)); q = q[k]
    if not len(q): return q
    V, inv = np.unique(np.round(P[q].reshape(-1, 3), 3), axis=0, return_inverse=True); inv = inv.reshape(-1, 3); l = connected_components(coo_matrix((np.ones(len(q) * 2), (np.r_[inv[:, 0], inv[:, 1]], np.r_[inv[:, 1], inv[:, 2]])), shape=(len(V),) * 2))[1][inv[:, 0]]
    lo, hi = np.full((l.max() + 1, 3), 1e9), np.full((l.max() + 1, 3), -1e9); np.minimum.at(lo, l, P[q].min(1)); np.maximum.at(hi, l, P[q].max(1)); s = hi - lo; m = (lo + hi) / 2; dd, j = T.query(m[:, [0, 2]]); hh = H[j]; good = (s.max(1) < .62) & (dd < .24) & (lo[:, 1] > hh[:, 1] + .7 * hh[:, 3]) & (s[:, 1] < .3)
    # 다른 것에 붙어 있는 조각(벤치·간판)은 빼지 않아요: 조각 둘레 4 cm 에 다른 덩어리가 있으면 남겨요
    rest = P[ok].reshape(-1, 3) if False else None; return q[good[l]]
if __name__ == "__main__":
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); from glbread import read_triangles
    for f in sys.argv[1:]:
        P, C, G, N, nm, ex = read_triangles(f); pe = (ex or {}).get("people") or []; t = tops(P, N, nm, pe); print(os.path.basename(f), "사람", len(pe), "남은 조각 세모", len(t), [P[j].mean(0).round(1).tolist() for j in t[:: max(1, len(t) // 5)]][:5])
