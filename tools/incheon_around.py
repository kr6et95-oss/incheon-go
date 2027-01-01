"""인천역 승강장에서 보이는 둘레 건물: 국토교통부 GIS건물통합정보(자리·층·높이)를 승강장 틀로 옮겨요 → data/incheon-around.json
틀: 걷는 장면(paeru) 좌표에서 지붕 남쪽 끝의 승강장 한가운데 P0 가 원점. x = −(북쪽으로 잰 거리), z = 서쪽(바다 쪽)이 +"""
import json, math, os
import numpy as np
from shapely.geometry import Polygon, box
H = os.path.dirname(os.path.abspath(__file__)); R = json.load(open(os.path.join(H, "data", "real_harbor.json"), encoding="utf-8"))["b"]
U = np.array([.1256, -.9921]); W = np.array([-.9921, -.1256]); P0 = np.array([-106.13, -7.2]) - W * 4.175
SKIP = {14418, 14424, 14426}                                                      # 역 본채 · 수인분당선 유리 역사 · 승강장 지붕은 따로 지어요
out = []
for i, r in enumerate(R):
    p = np.array(r[7], float)
    if i in SKIP or len(p) < 3: continue
    q = np.c_[-((p - P0) @ U), (p - P0) @ W]; c = q.mean(0); d = math.hypot(max(0, abs(c[0] + 150) - 150), max(0, abs(c[1]) - 12))
    if d > 620: continue
    fl, h = r[3] or 0, r[4] or 0; h = h if h > 2.5 else fl * 3.1 + (.9 if fl else 0)
    if h < 3.2 + .028 * d or not fl: continue
    g = Polygon(q).buffer(0).simplify(.6)
    if g.is_empty or g.geom_type != "Polygon" or g.area < 25 or g.intersects(box(-420, -12.6, 2, 40)) and not (g.centroid.y > 18.5): continue
    out.append([round(float(h), 1), int(fl), str(r[1] or "")[:2], [round(float(v), 1) for xy in list(g.exterior.coords)[:-1] for v in xy]])
out.sort(key=lambda b: -b[0]); json.dump({"note": "국토교통부 GIS건물통합정보 · [높이 m, 층, 구조, 꼭짓점…]", "b": out}, open(os.path.join(H, "..", "data", "incheon-around.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(len(out), "채", [b[:3] + [b[3][:2]] for b in out[:14]])
f = lambda x, z: [round(float(v), 1) for v in (-((np.array([x, z]) - P0) @ U), (np.array([x, z]) - P0) @ W)]
for n, a in dict(본채앞남=(-85.4, -29.3), 본채앞북=(-82.1, -54.4), 본채뒤남=(-93.9, -30.4), 본채뒤북=(-90.6, -55.5), 북채=(-83.8, -65.7), 수인1=(-81, -64.6), 수인2=(-77, -75.6), 수인3=(-72.7, -88), 통로=(-75.6, -106), 담=(-73.7, -111.9), 길서=(-64.9, -112), 월미바다=(-107.9, -4.9), 벽돌=(-122.2, -10.7), 벽돌2=(-142.3, -50.7)).items(): print(n, f(*a))
