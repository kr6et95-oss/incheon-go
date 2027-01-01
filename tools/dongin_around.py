"""동인천역 승강장에서 보이는 둘레 건물: 국토교통부 GIS건물통합정보(자리·층·높이)에서, 방음벽 너머로 실제로 보이는 높이의 것만 골라 승강장 틀로 옮겨요.
틀: x = 46 − u, z = −(v + 55.77)  (u·v 는 tools/dongin_station.py 의 FS: 역 건물 앞면을 따라 북서→남동, 바깥 남서쪽이 +)  → data/dongin-around.json"""
import json, math, os
import numpy as np
from shapely.geometry import Polygon
H = os.path.dirname(os.path.abspath(__file__)); R = json.load(open(os.path.join(H, "data", "real_harbor.json"), encoding="utf-8"))["b"]
A, T = np.array([1191.9, -25.5]), np.array([.683477, .729972]); N = np.array([-T[1], T[0]]); SKIP = {13521, 13523, 13524, 13532}      # 승강장 지붕 둘 · 역 건물 · 육교 옆 창고는 따로 지어요
out = []
for i, r in enumerate(R):
    p = np.array(r[7], float)
    if i in SKIP or len(p) < 3: continue
    q = np.c_[46 - (p - A) @ T, -((p - A) @ N + 55.77)]; c = q.mean(0); dx = max(0, abs(c[0] + 105) - 120); d = math.hypot(dx, max(0, abs(c[1]) - 11))
    if d > 900: continue
    fl, h = r[3] or 0, r[4] or 0; h = h if h > 3 else fl * 3.1 + (.9 if fl else 0)
    if c[1] < 0 and -45 < c[0] < 60 and c[1] > -75: continue                      # 역 건물 자리
    if h < 9.2 + .035 * d or abs(c[1]) < 15: continue
    g = Polygon(q).buffer(0).simplify(.6)
    if g.is_empty or g.geom_type != "Polygon" or g.area < 25: continue
    out.append([round(float(h), 1), int(fl or round(h / 3.1)), str(r[1] or "")[:2], [round(float(v), 1) for xy in list(g.exterior.coords)[:-1] for v in xy]])
out.sort(key=lambda b: -b[0]); json.dump({"note": "국토교통부 GIS건물통합정보 · [높이 m, 층, 구조, 꼭짓점…]", "b": out}, open(os.path.join(H, "..", "data", "dongin-around.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(len(out), "채", [b[:3] + [b[3][:2]] for b in out[:14]])
