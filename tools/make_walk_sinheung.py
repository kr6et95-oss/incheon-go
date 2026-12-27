"""신흥중학교 걸어 보기 장면의 움직이는 것(찻길의 차)과 자리 이름을 만듭니다. (AI 생성 아님, 2026-12-27)

건물·길·땅·물길은 make_town.py sinheung(+ sh_landmarks.py)이 만들어요. 여기서는 그 땅 높이를 그대로 빌려 와요.
사용: python -B tools/make_walk_sinheung.py            → assets/walk/sinheung.glb, assets/walk/sinheung-movers.glb
"""
import json, os, sys
import numpy as np
from shapely.geometry import LineString
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sh_landmarks as SH
from glbkit import Mesh, hexcol, save_parts
from walkkit import car
J = lambda n: json.load(open(os.path.join(HERE, "data", n), encoding="utf-8")); W = SH.Site({**J("harbor_osm.json"), "buildings": []}, J("real_sinheung.json")["b"]); H = lambda x, z: float(W.base(x, z)); PARTS = []; OUTD = os.path.join(HERE, "..", "assets", "walk")
def build(fn, *a, **k): m = Mesh(); fn(m, *a, **k); return m
CAR = {n: build(car, k, hexcol(c)) for n, k, c in (("car_w", "sedan", "#eceeef"), ("car_s", "sedan", "#a9aeb4"), ("car_k", "sedan", "#26292e"), ("car_b", "suv", "#3d5a78"), ("taxi", "taxi", "#d98a3a"), ("bus_b", "bus", "#2f6fc0"))}
def lane(P, off):
    l = LineString(P); n = max(2, int(l.length / 6)); out = []
    for i in range(n + 1): s = l.length * i / n; p, q = l.interpolate(max(0, s - 1)), l.interpolate(min(l.length, s + 1)); t = np.array([q.x - p.x, q.y - p.y]); t /= np.linalg.norm(t); c = l.interpolate(s); x, z = c.x - t[1] * off, c.y + t[0] * off; out.append([round(x, 2), round(H(x, z) + .02, 2), round(z, 2)])
    return out
A = [(1402, 2296), (1389, 2317), (1343, 2395), (1334, 2409), (1219, 2607)]; B = [(840, 2448), (900, 2492), (1003, 2566), (1066, 2611)]; C = [(1239, 2166), (1200, 2249), (1166, 2320)]
for li, (P, off, names, spd) in enumerate(((A, 3.2, ["car_w", "bus_b", "car_k"], 10.0), (A[::-1], 3.2, ["taxi", "car_s", "car_b"], 10.5), (B, 3.0, ["car_s", "bus_b"], 9.0), (B[::-1], 3.0, ["car_k", "car_w"], 9.0), (C, 1.6, ["car_w"], 5.5), (C[::-1], 1.6, ["car_b"], 5.5))):
    p = lane(P, off)
    for j, nm in enumerate(names): PARTS.append((f"drv{li}_{j}", nm, CAR[nm], tuple(p[0]), 0.0, {"kind": "drive", "path": p, "speed": spd, "phase": (j + .37 * li) / len(names), "lane": li, "half": 5.6 if nm.startswith("bus") else 2.4}))
sp = lambda x, z, d=.05: [round(x, 2), round(H(x, z) + d, 2), round(z, 2)]
SPOTS = {n: sp(x, z) for n, x, z in (("s-gate", 1154.0, 2341.0), ("k-gate", 1141.8, 2340.0), ("f-yard", 1112.0, 2340.0), ("f-garden", 1077.5, 2327.5), ("f-gym", 1012.0, 2331.5), ("f-hall", 1055.0, 2364.5), ("f-field", 1056.0, 2412.0), ("f-ball", 1050.0, 2461.6), ("f-court", 1032.0, 2383.0), ("f-bridge", 1116.9, 2480.6), ("f-stream", 1112.0, 2497.6), ("f-girls", 1168.0, 2331.0), ("n-gate", 1143.6, 2335.6), ("n-hall", 1070.0, 2368.0), ("n-ball", 1037.0, 2466.6), ("n-bridge", 1127.4, 2492.6), ("y-1983", 1090.0, 2336.0), ("y-1986", 1086.0, 2385.0), ("y-2006", 1040.0, 2331.0), ("c-ball", 1056.0, 2456.0), ("c-ball-to", 1044.0, 2369.0), ("p-front", 1056.0, 2434.0), ("p-bridge", 1137.0, 2488.2))}
extras = {"water": -60.0, "minWalkY": -3.0, "spots": SPOTS, "backdrop": "town"}
if __name__ == "__main__":
    m = Mesh(); m.box((1077.5, H(1077.5, 2322) + .1, 2322.0), (.4, .3, .4), hexcol("#6b5a42")); m.save(os.path.join(OUTD, "sinheung.glb"), "sinheung-walk"); save_parts(PARTS, os.path.join(OUTD, "sinheung-movers.glb"), "sinheung movers", extras); print("spots", len(SPOTS), "parts", len(PARTS))
