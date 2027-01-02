"""걷기 화면에 새로 지은 월미테마파크를 지도 모형과 멀리서 보는 모형으로 옮겨 담아요: python3 -B tools/wolmi_far.py <옛 모형 폴더>
· assets/walk/themepark-rides.glb      전망대·바다열차·갑문 장면에서 보이는 놀이기구(멈춘 모습). 건물과 땅은 wolmi-hand.glb 가 대신해요
· assets/wolmi-theme-park/wolmi-theme-park(-map).glb   지도 위 랜드마크: 새 구역 + 놀이기구 + 옛 모형의 북쪽 바닷가 길"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "hand")]
import numpy as np, shapely
from shapely.geometry import Polygon
import glbkit
from glbkit import Mesh, hexcol, take_foliage, FOLIAGE, tree_mark, bush_mark
from glbread import read_glb, accessor, read_triangles
import wolmi_park_geo as G, wolmi_rides as R
OX, OZ = 842.9, -540.7                                                             # 장면 좌표 → 지도 모형 좌표(랜드마크 가운데)
def put(M, m, pos=(0, 0, 0), yaw=0., k=1.):
    if not len(m.i): return
    P = np.asarray(m.p, float) * k; c, s = math.cos(yaw), math.sin(yaw); P = np.c_[P[:, 0] * c + P[:, 2] * s, P[:, 1], -P[:, 0] * s + P[:, 2] * c] + np.array(pos, float); b = len(M.p); M.p.extend(P); M.c.extend([[float(v) for v in q[:3]] for q in m.c]); M.i.extend(int(i) + b for i in m.i)
def old(js, bin_, cache, name):
    """옛 movers 의 한 조각(타가다 그릇·회전목마·드롭 좌석)"""
    q = next(n for n in js["nodes"] if n.get("name") == name); ch = js["nodes"][q["children"][0]]; m = Mesh()
    for p in js["meshes"][ch["mesh"]]["primitives"]:
        A = p["attributes"]; P = np.asarray(accessor(js, bin_, A["POSITION"], cache), float) * ch["scale"][0] + np.array(ch["translation"]); C = np.asarray(accessor(js, bin_, A["COLOR_0"], cache), float)[:, :3]; C = C / 255. if C.max() > 1.5 else C; I = accessor(js, bin_, p["indices"], cache).reshape(-1); b = len(m.p); m.p.extend(P); m.c.extend((C ** (1 / 2.2)).tolist()); m.i.extend((I.astype(int) + b).tolist())
    return m, q
def gond(c):
    """멀리서 볼 곤돌라: 몸통·지붕·창 기둥만"""
    m = Mesh(); w, wh = hexcol(c), hexcol("#eef0ee"); m.box((0, -2.5, 0), (1.94, .9, 1.94), w); [m.box((a * .92, -1.6, b * .92), (.1, 1.15, .1), wh) for a in (-1, 1) for b in (-1, 1)]; R.cone(m, 0, 0, -.45, 1.3, 1.15, .16, wh, 10); R.cone(m, 0, 0, -.29, 1.15, .1, .6, w, 10); m.box((0, .2, 0), (.1, .4, .1), wh); return m
def rides(base, lite=False):
    M = Mesh(); x, z, H, r = G.WHEEL; yw = .097; js, b = read_glb(os.path.join(base, "themepark-movers.glb")); cache = {}; put(M, R.wheel(), (x, H, z), yw)
    for i in range(36): t = 2 * math.pi * (i + .5) / 36; lz = r * math.cos(t); put(M, gond(("#e0b02a", "#2f9e98", "#d8352c", "#6a4fc0")[i % 4]), (x + math.sin(yw) * lz, H + r * math.sin(t), z + math.cos(yw) * lz), yw)
    put(M, R.ship(), (G.SHIP[0], R.Y0 + 21.5, G.SHIP[1]), math.pi / 2); put(M, R.balloon(), (G.OCTO[0], R.Y0 + 1., G.OCTO[1])); put(M, R.jump(), (G.JUMP[0], R.Y0 + .86, G.JUMP[1]))
    m, _ = old(js, b, cache, "tp-bowl"); put(M, m, (G.TAGADA[0], 2.05, G.TAGADA[1])); m, _ = old(js, b, cache, "tp-carousel"); q = np.array(m.c); k = (q[:, 0] > .6) & (q[:, 1] < q[:, 0] * .7) & (q[:, 2] < q[:, 0] * .7); q[k] = np.c_[q[k, 0] * .2, q[k, 0] * .45, q[k, 0] * .9]; m.c = q.tolist(); put(M, m, (G.CARO[0], .3, G.CARO[1]), 0, .66)
    dr = sorted(n["name"] for n in js["nodes"] if str(n.get("name", "")).startswith("tp-drop"))[0]; m, q = old(js, b, cache, dr); put(M, m, (G.TOWER[0], 34., G.TOWER[1]), .45, 1.15); return M
def texts(h, M, big):
    """간판 글씨(걷기 화면은 따로 그리지만 지도 모형은 도형으로 새겨요)"""
    from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties; from paeru_china6 import wtext, FONT_; from townkit import Fr
    for s in h.W.signs:
        if s["h"] < big or not s["t"].strip(): continue
        n = np.array((math.sin(s["yaw"]), math.cos(s["yaw"]))); t = np.array((n[1], -n[0])); b = TextPath((0, 0), s["t"], size=100, prop=FontProperties(fname=FONT_)).get_extents(); hh = min(s["h"] * .66, s["w"] * .94 * b.height / max(b.width, 1e-6)); wtext(M, Fr((s["at"][0], s["at"][2]), t, n), 0, s["at"][1], .02, hh * b.width / b.height, hh, s["t"], s["fg"], .01)
def clip(m, f, small=0.):
    if not len(m.i): return Mesh()
    P = np.array([[float(v) for v in p[:3]] for p in m.p]); I = np.array(m.i, int).reshape(-1, 3); T = P[I]; c = T.mean(1); k = f(c[:, 0], c[:, 2])
    if small: a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2; k &= a > small
    o = Mesh(); C = m.c; J = I[k].reshape(-1); o.p = [P[i] for i in J]; o.c = [np.round(np.asarray(C[i], float)[:3], 4) + 3e-5 for i in J]; o.i = list(range(len(J))); return o
def main():
    base = sys.argv[1]; W = os.path.join(HERE, "..", "assets", "walk"); A = os.path.join(HERE, "..", "assets", "wolmi-theme-park"); S = rides(base); far = Mesh(); put(far, S, (OX, 0, OZ)); far.save(os.path.join(W, "themepark-rides.glb"), "themepark-rides"); print("가장 낮은 곳", min(p[1] for p in far.p))
    import handkit; handkit.GOV_ = []; import wolmi_park as WP; [v.clear() for v in FOLIAGE.values()]; h = WP.build(); texts(h, h.W.D, .8); hand = [take_foliage(m) for m in (h.GF, h.GO, h.W.G, h.W.GN, h.W.D)]; trees = {k: list(v) for k, v in FOLIAGE.items()}; [v.clear() for v in FOLIAGE.values()]
    keep = Polygon([(-985., 470.), *[q for q in G.east(G.CW, .2)], (-985., 632.)]).buffer(0); shapely.prepare(keep); inn = lambda x, z: shapely.contains_xy(keep, x, z); P, C, *_ = read_triangles(os.path.join(base, "map-old.glb")); P = np.asarray(P, float).reshape(-1, 3, 3); c = P.mean(1); k = c[:, 2] - OZ < 484.; Pn, Cn = P[k], np.asarray(C)[k][:, :, :3] / 255.
    for name, small in (("wolmi-theme-park", .0), ("wolmi-theme-park-map", .006)):
        M = Mesh(); [put(M, clip(m, inn, small if j == 4 else 0.), (OX, 0, OZ)) for j, m in enumerate(hand)]; put(M, S, (OX, 0, OZ)); b = len(M.p); M.p.extend(Pn.reshape(-1, 3)); M.c.extend((np.clip(Cn.reshape(-1, 3), 0, 1) ** (1 / 2.2)).tolist()); M.i.extend(range(b, b + len(Pn) * 3))
        for q in trees.get("trees", []):
            if inn(q[0], q[2]): tree_mark(M, q[0] + OX, q[1], q[2] + OZ, q[3], glbkit.FOL_KINDS[int(q[4])] if len(q) > 4 and not isinstance(q[4], str) else "zelkova")
        M.p[:] = [np.array((p[0], max(float(p[1]), -1.2), p[2])) for p in M.p]; print(name, "세모", len(M.i) // 3); M.save(os.path.join(A, name + ".glb"), name)       # 지도에서는 밑면이 지도 땅에 앉으니, 바다로 내려가는 돌비탈은 얕게
if __name__ == "__main__": main()
