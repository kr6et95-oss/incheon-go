"""금곡로를 오가는 차의 길을 새로 잰 차로 가운데로 옮겨요: python3 -B tools/hand/baedari_lanes.py
assets/walk/baedari-movers.glb 의 drv3_*(동쪽으로), drv4_*(서쪽으로) 가운데 x 1600~1757 만 고치고, 높이는 지은 바닥(baedari-hand.glb)에서 재요. 되풀이해 돌려도 결과가 같아요."""
import sys, os, json, gzip, struct
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import numpy as np
from glbread import read_triangles, raw
A = os.path.join(HERE, "..", "..", "assets", "walk"); P_ = os.path.join(A, "baedari-movers.glb")
zc = lambda x: 316.8 - .318 * (x - 1690.8)
E_ = [(1600.4, 321.4), (1611, 323.9), (1621, 325.5), (1630.6, 326.15), (1640.6, 326.9), (1649, 327.1), (1655.5, 326.5), (1661, 325.5), (1666, 324.3), (1671, 323.0), (1677, 321.3), (1682, 320.0), (1687, 318.9), (1692, 317.9), (1698, 316.1)] + [(x, zc(x) + 1.7) for x in np.arange(1704, 1754, 6.)]
W_ = [(1752.5, zc(1752.5) - 1.5)] + [(x, zc(x) - 1.5) for x in np.arange(1746, 1690, -6.)] + [(1686, 316.6), (1680, 317.9), (1674, 319.2), (1668, 320.4), (1661, 322.3), (1654, 323.9), (1648, 324.35), (1640.6, 324.2), (1630.6, 323.4), (1621, 322.8), (1611, 321.2), (1601, 319.3)]
T, _, _, N, names, _ = read_triangles(os.path.join(A, "baedari-hand.glb")); k = np.array(["land" in n and "nowalk" not in n for n in names])[N]; T = T[k]
def hy(x, z):
    a, b, c = T[:, 0], T[:, 1], T[:, 2]; D = (b[:, 2] - c[:, 2]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 2] - c[:, 2]); ok = abs(D) > 1e-7; D = np.where(ok, D, 1.); u = ((b[:, 2] - c[:, 2]) * (x - c[:, 0]) + (c[:, 0] - b[:, 0]) * (z - c[:, 2])) / D; v = ((c[:, 2] - a[:, 2]) * (x - c[:, 0]) + (a[:, 0] - c[:, 0]) * (z - c[:, 2])) / D; q = ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6); y = (u * a[:, 1] + v * b[:, 1] + (1 - u - v) * c[:, 1])[q]; y = y[(y > 1.3) & (y < 2.3)]; return float(max(y)) if len(y) else None
b = raw(P_); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); rest = b[20 + n:]; c = 0
for q in j["nodes"]:
    e = q.get("extras") or {}; nm = q.get("name", "")
    if e.get("kind") != "drive" or nm[:5] not in ("drv3_", "drv4_"): continue
    new = E_ if nm.startswith("drv3_") else W_; old = e["path"]; inn = [i for i, v in enumerate(old) if 1597 < v[0] < 1756.5 and 285 < v[2] < 335]; i0, i1 = inn[0], inn[-1]; mid = []
    for x, z in new: y = hy(x, z); mid.append([round(float(x), 2), round((y if y is not None else float(np.interp(x, sorted(v[0] for v in old), [v[1] for v in sorted(old)]))) + .02, 2), round(float(z), 2)])
    e["path"] = old[:i0] + mid + old[i1 + 1:]; c += 1; c < 2 and print(mid)
t = json.dumps(j, ensure_ascii=False, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4); out = struct.pack("<4sII", b"glTF", 2, 20 + len(t) + len(rest)) + struct.pack("<I4s", len(t), b"JSON") + t + rest; open(P_, "wb").write(gzip.compress(out, 9, mtime=0)); print("고친 차", c)
