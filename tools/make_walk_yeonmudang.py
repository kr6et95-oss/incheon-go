"""연무당 옛터·강화산성 서문 걸어 보기 장면의 움직이는 것(찻길의 차)과 자리 이름을 만듭니다. (AI 생성 아님, 2026-12-27)

건물·길·땅·성벽은 make_town.py yeonmudang(+ ym_landmarks.py)이 만들어요. 여기서는 그 땅 높이를 그대로 빌려 와요.
사용: python -B tools/make_walk_yeonmudang.py            → assets/walk/yeonmudang.glb, assets/walk/yeonmudang-movers.glb
"""
import os, sys
import numpy as np
from shapely.geometry import LineString
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ym_landmarks as YM
from ym_landmarks import s2, S2, g_, wg, SF
from glbkit import Mesh, hexcol, save_parts
from walkkit import car
W = YM.Site({"buildings": []}); H = lambda x, z: float(W.base(x, z)); PARTS = []; OUTD = os.path.join(HERE, "..", "assets", "walk")
def build(fn, *a, **k): m = Mesh(); fn(m, *a, **k); return m
CAR = {n: build(car, k, hexcol(c)) for n, k, c in (("car_w", "sedan", "#eceeef"), ("car_s", "sedan", "#a9aeb4"), ("car_k", "sedan", "#26292e"), ("car_b", "suv", "#3d5a78"), ("taxi", "taxi", "#d98a3a"), ("bus_g", "bus", "#3f8a4f"))}
def lane(P, off):
    l = LineString(P); n = max(2, int(l.length / 6)); out = []
    for i in range(n + 1): s = l.length * i / n; p, q = l.interpolate(max(0, s - 1)), l.interpolate(min(l.length, s + 1)); t = np.array([q.x - p.x, q.y - p.y]); t /= np.linalg.norm(t); c = l.interpolate(s); x, z = c.x - t[1] * off, c.y + t[0] * off; out.append([round(x, 2), round(H(x, z) + .02, 2), round(z, 2)])
    return out
M_ = YM.MAIN; G_ = YM.MAIN[::-1][:9] + S2([(-722, 170)]) + YM.GOBI[1:]
for li, (P, off, names, spd) in enumerate(((M_, 2.2, ["car_w", "bus_g", "car_s"], 11.0), (M_, 5.2, ["car_b", "taxi"], 9.5), (M_[::-1], 2.2, ["car_s", "car_b"], 11.0), (M_[::-1], 5.2, ["car_k", "car_w"], 9.5), (YM.GOBI[::-1][:-1] + S2([(-722, 170)]) + YM.MAIN[10:], 2.0, ["car_s", "car_k"], 8.0))):
    p = lane(P, off)
    for j, nm in enumerate(names): PARTS.append((f"drv{li}_{j}", nm, CAR[nm], tuple(p[0]), 0.0, {"kind": "drive", "path": p, "speed": spd, "phase": (j + .37 * li) / len(names), "lane": li, "half": 5.6 if nm.startswith("bus") else 2.4}))
sp = lambda p, y=None, d=.05: [round(float(p[0]), 2), round(float((H(*p) if y is None else y) + d), 2), round(float(p[1]), 2)]; T = .05 + YM.HG
def onwall(u, e=1.5): q, r = YM.L_N.interpolate(u), YM.L_N.interpolate(u + .5); t = np.array([r.x - q.x, r.y - q.y]) / .5; n = np.array([-t[1], t[0]]); n = n if n[0] > 0 else -n; return (float(q.x + n[0] * e), float(q.y + n[1] * e)), float(YM.hN(u))
w1, h1 = onwall(34); w2, h2 = onwall(62); w3, h3 = onwall(20); w4, h4 = onwall(50)
SPOTS = {"start": sp(s2(-665.4, 161.0)), "look": sp(s2(-692.0, 150.0), 2.6), "f-gate": sp(g_(0, 7.0)), "f-arch": sp(g_(0, 0), .05), "f-pav": sp(g_(-1.8, -.2), T + .12), "f-wall": sp(w1, h1), "f-tree": sp(s2(-690.8, 167.6)), "f-west": sp(s2(-708.5, 134.5)), "f-stone": sp(SF.uv(0, 1.9), H(*SF.uv(0, 0)) + .3), "f-lawn": sp(s2(-664.0, 204.0)), "f-suseok": sp(s2(-713.0, 236.6)), "f-top": sp(wg(0, .6), YM.HWG + .1), "f-bridge": sp(s2(-628.0, 233.2), 1.07), "f-south": sp(s2(-712.0, 201.0)),
         "n-gate": sp(g_(3.4, 8.2)), "n-pav": sp(g_(3.5, 1.0), T + .12), "n-stone": sp(SF.uv(2.6, 2.0), H(*SF.uv(0, 0)) + .3), "n-suseok": sp(s2(-718.0, 237.0)), "n-wall": sp(w3, h3),
         "y-1232": sp(w2, h2), "y-1711": sp(g_(-4.4, 9.4)), "y-1870": sp(s2(-672.0, 200.6)), "y-1876": sp(s2(-692.4, 203.0)), "y-1900": sp(s2(-722.4, 239.4)), "y-1977": sp(s2(-705.0, 144.6)),
         "c-flag": sp(s2(-655.0, 203.0)), "c-flag-to": sp(g_(1.2, -.4), T + .12), "c-stone": sp(s2(-652.0, 199.4)), "c-stone-to": sp(s2(-709.6, 199.8)), "p-gate": sp(s2(-673.0, 163.0)), "p-west": sp(s2(-713.6, 134.2)), "p-suseok": sp(s2(-703.6, 238.2)), "p-wall": sp(w4, h4)}
extras = {"water": -60.0, "minWalkY": -4.0, "spots": SPOTS, "backdrop": ["hills"], "hillList": YM.hills(), "fogAt": [700, 9000], "camFar": 5200}
if __name__ == "__main__":
    m = Mesh(); q = s2(-675.0, 171.2); m.box((q[0], H(*q) - .3, q[1]), (.2, .2, .2), hexcol("#6b5a42")); m.save(os.path.join(OUTD, "yeonmudang.glb"), "yeonmudang-walk"); save_parts(PARTS, os.path.join(OUTD, "yeonmudang-movers.glb"), "yeonmudang movers", extras); print("spots", len(SPOTS), "parts", len(PARTS)); print({k: v for k, v in SPOTS.items() if k in ("f-wall", "y-1232", "f-stone", "f-pav", "n-wall")})
