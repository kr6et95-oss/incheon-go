"""구역 울타리를 따라 옛 바닥 높이를 재서 적어요(이음매에 턱이 지지 않게): python3 -B tools/hand/join.py <모듈> <바닥 덤프.json>
덤프는 걷어 내기 전 장면의 바닥 세모예요. 결과: join_<모듈>.json [[x, z, [높이 …]], …]"""
import sys, os, json, base64, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, shapely
from shapely.geometry import Polygon
m, f = sys.argv[1:3]; d = json.load(open(f)); P = np.frombuffer(base64.b64decode(d["p"]), np.float32).reshape(-1, 3, 3).astype(float); Z = Polygon(importlib.import_module(m).ZONE); b = Z.buffer(2).bounds; k = (P[:, :, 0].max(1) > b[0]) & (P[:, :, 0].min(1) < b[2]) & (P[:, :, 2].max(1) > b[1]) & (P[:, :, 2].min(1) < b[3]); P = P[k]; T = shapely.STRtree(shapely.polygons(P[:, :, [0, 2]])); out = []
R = Z.exterior.parallel_offset(.06, "right" if Z.exterior.is_ccw else "left", join_style=2); R = max(getattr(R, "geoms", [R]), key=lambda g: g.length)
for s in np.arange(0, R.length, .7):
    p = R.interpolate(s); H = set()
    for t in T.query(p, predicate="intersects"):
        A, B, C = P[t]; D = (B[2] - C[2]) * (A[0] - C[0]) + (C[0] - B[0]) * (A[2] - C[2])
        if abs(D) < 1e-9: continue
        u = ((B[2] - C[2]) * (p.x - C[0]) + (C[0] - B[0]) * (p.y - C[2])) / D; v = ((C[2] - A[2]) * (p.x - C[0]) + (A[0] - C[0]) * (p.y - C[2])) / D; H.add(round(float(u * A[1] + v * B[1] + (1 - u - v) * C[1]), 3))
    if H: q = sorted(H, reverse=True); q = [h for i, h in enumerate(q) if i == 0 or q[i - 1] - h > .3]; out.append([round(p.x, 2), round(p.y, 2), q])      # 겹겹이 깔린 바닥은 맨 위만
json.dump(out, open(os.path.join(HERE, f"join_{m}.json"), "w"), separators=(",", ":")); print(m, len(out), "/", int(R.length / .7))
