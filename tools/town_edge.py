"""걸어 보기 장면 가장자리의 바닥 높이를 골라 tools/data/town_edge_<장면>.json 으로 남겨요 (둘레 동네를 이어 붙일 때 높이를 맞추려고).
입력: 게임을 열어 뽑은 걷는 칸 높이(plan.mjs 의 -floor.bin, -meta.json). 사용: python tools/town_edge.py <장면> <plan 머리> "x,z x,z …"(원래 장면 자리 다각형)"""
import json, math, os, sys
import numpy as np
from shapely.geometry import Polygon, Point
name, pre, kp = sys.argv[1:4]; HERE = os.path.dirname(os.path.abspath(__file__)); K = Polygon([tuple(map(float, q.split(","))) for q in kp.split()])
m = json.load(open(pre + "-meta.json")); F = np.fromfile(pre + "-floor.bin", np.int16).reshape(m["gH"], m["gW"]); out = []
j, i = np.nonzero(F > -32768); X, Z = m["gx0"] + (i + .5) * m["cell"], m["gz0"] + (j + .5) * m["cell"]; Y = F[j, i] / 100
L = K.exterior; n = int(L.length / 2.5)
for k in range(n):
    p = L.interpolate(L.length * k / n); d = np.hypot(X - p.x, Z - p.y); a = np.argsort(d)[:6]
    if d[a[0]] < float(os.environ.get("REACH", 4.4)): out.append([round(p.x, 2), round(p.y, 2), round(float(np.median(Y[a])), 3)])
json.dump({"pts": out}, open(os.path.join(HERE, "data", f"town_edge_{name}.json"), "w")); print(name, len(out), "of", n)
