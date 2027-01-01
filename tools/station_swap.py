"""동인천역 안(tools/dongin_station.py)만 새로 지어 지금 게임에 든 모형에 바꿔 끼워요: python3 -B tools/station_swap.py [--write]
1. assets/walk/baedari.glb: 역 조각(x < 1400)만 새것으로. 책방·박물관 안 조각은 그대로 둬요(숨은 면을 걷어 둔 것이라 통째로 다시 짓지 않아요).
2. assets/walk/baedari-movers.glb: 실내 상자·간판·자리·등만 새것으로.
3. assets/walk/baedari-town.glb: 들머리 홀 뒤를 막던 벽을 떼고, 계단과 에스컬레이터 굴에 드는 땅을 도려내요(tools/mend_glb.mjs).
--write 없이 돌리면 /tmp/w/sw 에만 써요."""
import sys, os, json, gzip, struct, subprocess, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
import numpy as np, shapely
from shapely.geometry import Polygon
import glbkit, dongin_station as DS
from glbkit import save_tile_groups
from glbread import read_triangles, raw
W = os.path.join(HERE, "..", "assets", "walk"); OUT = W if "--write" in sys.argv else "/tmp/w/sw"; os.makedirs(OUT, exist_ok=True); MO = next(p for p in ("/home/claude/mo/package.json", "/home/claude/gt/package.json") if os.path.exists(p)); STA = lambda x, z: 1180 < x < 1300 and -110 < z < 0
def load(p): b = raw(p); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); o = 20 + n; m = struct.unpack("<I", b[o:o + 4])[0]; return j, b[o + 8:o + 8 + m]
def store(p, j, bb):
    bb = bb + bytes(-len(bb) % 4); j["buffers"][0]["byteLength"] = len(bb); t = json.dumps(j, ensure_ascii=False, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4)
    open(p, "wb").write(gzip.compress(struct.pack("<4sII", b"glTF", 2, 28 + len(t) + len(bb)) + struct.pack("<I4s", len(t), b"JSON") + t + struct.pack("<I4s", len(bb), b"BIN\0") + bb, 9, mtime=0))
ST = DS.station(); G = [(ST.S, "baedari-walkin", "1"), (ST.D, "baedari-nowalk-detail", "0"), (ST.C, "baedari-nowalk-ceil", "0"), (ST.P, "baedari-nowalk-pane", "0")]; bake = {n: b for _, n, b in G}; p0 = glbkit._pack
def tuned(mesh, name): os.environ["GLB_BAKE"] = "0" if os.environ.get("DD_FAST") else bake.get(name.rsplit(" ", 1)[0], "1"); return p0(mesh, name)
glbkit._pack = tuned; tmp = os.path.join(OUT, "_station.glb"); save_tile_groups([(m, n, 200.0) for m, n, _ in G], tmp, "baedari-walk"); glbkit._pack = p0
# 1. 끼워 넣기
A, ab = load(os.path.join(W, "baedari.glb")); B, bb = load(tmp); os.remove(tmp); ms = [q for q in A["nodes"] if "mesh" in q and q.get("translation", [0])[0] > 1400]; assert ms and all("mesh" in q for q in A["nodes"]), "노드 꼴이 달라요"
ab += bytes(-len(ab) % 8); nv, na, nm = len(A["bufferViews"]), len(A["accessors"]), len(A["meshes"]); fb = len(A["buffers"]) - 1; fo = A["buffers"][fb]["byteLength"]; fo += -fo % 8; mt = {m["name"]: i for i, m in enumerate(A["materials"])}
for v in B["bufferViews"]: e = v["extensions"]["EXT_meshopt_compression"]; e["byteOffset"] = e.get("byteOffset", 0) + len(ab); v["byteOffset"] = v.get("byteOffset", 0) + fo; v["buffer"] = fb
for a in B["accessors"]: a["bufferView"] += nv
for m in B["meshes"]:
    for p in m["primitives"]: p["attributes"] = {k: v + na for k, v in p["attributes"].items()}; p["indices"] += na; p["material"] = mt[B["materials"][p["material"]]["name"]]
for q in B["nodes"]: q["mesh"] += nm
A["bufferViews"] += B["bufferViews"]; A["accessors"] += B["accessors"]; A["meshes"] += B["meshes"]; A["buffers"][fb]["byteLength"] = fo + B["buffers"][-1]["byteLength"]; A["nodes"] = ms + B["nodes"]; A["scenes"][0]["nodes"] = list(range(len(A["nodes"]))); use = sorted({q["mesh"] for q in A["nodes"]}); ix = {m: i for i, m in enumerate(use)}; A["meshes"] = [A["meshes"][m] for m in use]
for q in A["nodes"]: q["mesh"] = ix[q["mesh"]]
dst = os.path.join(OUT, "baedari.glb"); store(dst, A, ab + bb); print(subprocess.run(["node", os.path.join(HERE, "pack_glb.mjs"), dst], capture_output=True, text=True, env={**os.environ, "MO": MO}).stdout.strip())
# 2. 곁들인 자료
M, mb = load(os.path.join(W, "baedari-movers.glb")); E = M["scenes"][0]["extras"]; E["minWalkY"] = round(DS.YP - 1.6, 1); E["hall"] = DS.BOX; E["ground"]["holes"] = [[[round(float(v), 2) for v in DS.FS.uv(*q)] for q in ((2.45, -7.3), (DS.EE + .2, -7.3), (DS.EE + .2, -81.2), (2.45, -81.2))]]
E["signs"] = [q for q in E["signs"] if not STA(q["at"][0], q["at"][2])] + ST.signs; E["spots"].update(ST.spots); L = E["night"]["glow"]["lamp"]; E["night"]["glow"]["lamp"] = [q for q in L if not STA(q[0], q[2])] + ST.glow; store(os.path.join(OUT, "baedari-movers.glb"), M, mb); print("간판", len(ST.signs), "등", len(L), "→", len(E["night"]["glow"]["lamp"]))
# 3. 옛 벽과 땅
src = os.path.join(W, "baedari-town.glb"); dst = os.path.join(OUT, "baedari-town.glb"); dst != src and shutil.copy(src, dst); P, C, GL, N, names, _ = read_triangles(src); n_ = np.array([-DS.T_[1], DS.T_[0]]); d = P[:, :, [0, 2]] - DS.A_; Q = np.stack([d @ DS.T_, P[:, :, 1], d @ n_], 2); lo, hi = Q.min(1), Q.max(1); c = P.mean(1); R = lambda v: [round(float(x), 4) for x in v]
wall = (lo[:, 0] > 2.38) & (hi[:, 0] < 13.9) & (lo[:, 1] > DS.YD - .02) & (hi[:, 1] < 6.7) & (lo[:, 2] > -7.56) & (hi[:, 2] < -7.12); holes = shapely.union_all([Polygon(DS.quad4(DS.FS, 2.7, DS.S2B + .15, DS.PZ1 - .1, DS.SLW + .1)), *[Polygon(q) for q in DS.ESCQ]])
nn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); up = np.abs(nn[:, 1]) > .6 * np.linalg.norm(nn, axis=1); land = np.array(["land" in k for k in names])[N]; pl = shapely.polygons(np.concatenate([P[:, :, [0, 2]], P[:, :1, [0, 2]]], 1)); near = land & up & (c[:, 1] < 1.3) & (c[:, 1] > -1.5); near[near] = shapely.intersects(pl[near], holes); carve, cut = [], [R(c[i]) for i in np.flatnonzero(wall)]
for i in np.flatnonzero(near):
    if pl[i].intersection(holes).area < .03: continue
    ab_ = np.linalg.solve(np.c_[P[i][:, [0, 2]], np.ones(3)], P[i][:, 1]); out = []
    for g in getattr(pl[i].difference(holes), "geoms", [pl[i].difference(holes)]):
        if g.geom_type != "Polygon" or g.area < 1e-4: continue
        for t in shapely.constrained_delaunay_triangles(g).geoms: v = np.array(t.exterior.coords)[:3]; V = np.c_[v[:, 0], v @ ab_[:2] + ab_[2], v[:, 1]]; k = np.cross(V[1] - V[0], V[2] - V[0]); out.append(R((V if k[1] > 0 else V[::-1]).ravel()))
    carve.append([names[N[i]], *R(c[i]), [int(v) for v in C[i].mean(0).round()], out]) if out else cut.append(R(c[i]))
t = os.path.join(OUT, "_mend.json"); json.dump(dict(carve=carve, cut=cut), open(t, "w")); print("벽", int(wall.sum()), "땅", len(carve)); r = subprocess.run(["node", os.path.join(HERE, "mend_glb.mjs"), dst, t], capture_output=True, text=True, env={**os.environ, "MO": MO}); print(r.stdout.strip()[-400:], r.stderr[-600:]); os.remove(t)
