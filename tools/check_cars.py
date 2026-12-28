"""세워 둔 차끼리 겹쳤는지, 벽이나 건물에 박혔는지 모든 걸어 보기 장면에서 셈해요: python3 -B tools/check_cars.py [--fix]
차 한 대 = [x, y, z, 방향, 기울기, 종류, 빛깔]. 앞은 +x(방향 0), 크기는 assets/walk/parked.glb 의 모형에서 재요."""
import sys, os, json, struct, re, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, shapely
from shapely.geometry import Polygon
from glbread import raw, read_triangles
A = os.path.join(HERE, "..", "assets", "walk"); KD = ["sedan", "suv", "truck", "van"]
def extras(f): b = raw(f); n = struct.unpack("<I", b[12:16])[0]; return json.loads(b[20:20 + n])["scenes"][0].get("extras") or {}
def dims():
    P, C, G, N, nm, _ = read_triangles(os.path.join(A, "parked.glb")); o = {}
    for k in KD: m = np.array(["pk-" + k in nm[i] for i in N]); q = P[m]; o[k] = (q.min((0, 1)), q.max((0, 1)))
    return o
def box(c, D, e=0.0):
    x, y, z, a, k, kd = c[:6]; lo, hi = D[KD[kd]]; ca, sa = math.cos(a), math.sin(a)
    return Polygon([(x + u * ca + v * sa, z - u * sa + v * ca) for u, v in ((lo[0] + e, lo[2] + e), (hi[0] - e, lo[2] + e), (hi[0] - e, hi[2] - e), (lo[0] + e, hi[2] - e))])
def scenes():
    w = open(os.path.join(HERE, "..", "data", "world.js")).read()
    for m in re.finditer(r"model: \{([^}]*)\}", w): yield {k: os.path.normpath(os.path.join(HERE, "..", v)) for k, v in re.findall(r'(\w+): "(\./assets/walk/[^"?]+\.glb)', m[1])}
def segs(files, L):
    """차 둘레 4 m 안의 세운 면(담·벽·기둥)을 바닥에 내린 선과 높이"""
    T = shapely.STRtree([shapely.Point(c[2][0], c[2][2]).buffer(5.5) for c in L]); G, Y = [], []
    for f in files:
        if not os.path.exists(f) or "movers" in f: continue
        P = read_triangles(f)[0]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); l = np.linalg.norm(n, axis=1); P = P[(l > 1e-4) & (np.abs(n[:, 1]) < .35 * l)]
        g = shapely.linestrings(np.concatenate([P[:, :, [0, 2]], P[:, :1, [0, 2]]], 1)); k = np.unique(T.query(g, predicate="intersects")[0]); G.append(g[k]); Y.append(np.c_[P[k][:, :, 1].min(1), P[k][:, :, 1].max(1)])
    return np.concatenate(G), np.concatenate(Y)
def main():
    D = dims(); print({k: (v[1] - v[0]).round(2).tolist() for k, v in D.items()}); fix = "--fix" in sys.argv; done = set()
    for s in scenes():
        L = [(f, i, c) for f in s.values() for i, c in enumerate(extras(f).get("parked") or [])]; key = tuple(sorted(set(s.values())))
        if not L or key in done: continue
        done.add(key); G, Y = segs(key, L); WT = shapely.STRtree(G); B = [box(c, D) for _, _, c in L]; T = shapely.STRtree(B)
        def bad(b, y, j, B=B):
            q = b.buffer(-.1); k = WT.query(q, predicate="intersects"); k = k[(Y[k, 1] > y + .5) & (Y[k, 0] < y + 1.25)] if len(k) else k; w = float(shapely.length(shapely.intersection(G[k], q)).sum()) / 2 if len(k) else 0.
            o = [m for m in T.query(b.buffer(3)) if m != j and B[m] is not None and abs(L[m][2][1] - y) < 1.6 and B[m].buffer(-.02).intersects(b)]; return (w if w > .1 else 0.), o
        H = [(j, *bad(B[j], L[j][2][1], j)) for j in range(len(L))]; H = [h for h in H if h[1] or h[2]]; print("·".join(os.path.basename(f)[:-4] for f in key if "movers" not in f), len(L), "고칠 차", len(H)); edit = {}
        for j, w, o in H:
            f, i, c = L[j]; w, o = bad(B[j], c[1], j)
            if not w and not o: continue                                       # 짝이 이미 비켰어요
            ca, sa = math.cos(c[3]), math.sin(c[3]); best = None
            for r, u, v, t in sorted((math.hypot(u, v * 1.2) + abs(t) * 4, u, v, t) for u in np.arange(-2.25, 2.26, .15) for v in np.arange(-1.2, 1.21, .15) for t in (0, .08, -.08, .16, -.16)):
                n = [c[0] + u * ca + v * sa, c[1], c[2] - u * sa + v * ca, c[3] + t, *c[4:]]; b = box(n, D); w2, o2 = bad(b, c[1], j)
                if not w2 and not o2: best = n; break
            print(f"   {os.path.basename(f)[:-4]}#{i} ({c[0]:.2f},{c[2]:.2f}) {KD[c[5]]} 벽 {w:.1f} 차 {[L[m][1] for m in o]} →", f"({best[0]:.2f},{best[2]:.2f}) {r:.2f} m" if best else "치워요")
            if best: B[j] = box(best, D); L[j] = (f, i, best)
            else: B[j] = None
            edit.setdefault(f, {})[i] = best
        if fix:
            for f, m in edit.items():
                if "paeru" in f:                                               # 손으로 그린 구역: 옮길 자리를 적어 두면 handkit 의 car() 가 읽어요
                    q = os.path.join(HERE, "data", "car_nudge.json"); N_ = json.load(open(q)) if os.path.exists(q) else {}; e = extras(f)["parked"]
                    for i, b in m.items(): N_[f"{e[i][0]:.1f},{e[i][2]:.1f}"] = [round(b[0], 2), round(b[2], 2), round(b[3], 3)] if b else 0
                    json.dump(N_, open(q, "w"), indent=0)
                    if "hand" in f: continue
                save(f, lambda e: move(e, {i: ([b[0], b[2], b[3]] if b else 0) for i, b in m.items()}))
def move(e, m):
    """차를 옮기거나(번호 → [x, z, 방향]) 치우고(0), 그 차를 두른 울타리 네 줄도 함께 옮겨요"""
    P, F = e["parked"], e.get("fences") or []; mid = shapely.points([((q[0] + q[2]) / 2, (q[1] + q[3]) / 2) if len(q) == 6 else (1e9, 1e9) for q in F]) if F else []; T = shapely.STRtree(mid) if F else None; drop = set(); R = lambda v: round(float(v), 2)
    for i, b in m.items():
        c = P[i]; ca, sa = math.cos(c[3]), math.sin(c[3])
        for k in (T.query(Polygon([(c[0] + u * ca + v * sa, c[2] - u * sa + v * ca) for u, v in ((-2.7, -1.35), (2.7, -1.35), (2.7, 1.35), (-2.7, 1.35))]), predicate="contains") if F else []):
            q = F[k]; w = [((x - c[0]) * ca - (z - c[2]) * sa, (x - c[0]) * sa + (z - c[2]) * ca) for x, z in (q[:2], q[2:4])]
            if max(abs(u) for u, _ in w) > 2.75 or max(abs(v) for _, v in w) > 1.4: continue
            if not b: drop.add(int(k)); continue
            cb, sb = math.cos(b[2]), math.sin(b[2]); F[k] = [*(R(v_) for u, v in w for v_ in (b[0] + u * cb + v * sb, b[1] - u * sb + v * cb)), *q[4:]]
        if b: P[i] = [R(b[0]), c[1], R(b[1]), round(b[2], 3), *c[4:]]
    e["parked"] = [c for i, c in enumerate(P) if m.get(i, 1)]
    if F: e["fences"] = [q for k, q in enumerate(F) if k not in drop]
def nudged(e, N):
    """car_nudge.json 대로 (cut.py 가 옛 둘레 동네를 다시 자를 때)"""
    m = {}
    for i, c in enumerate(e["parked"]):
        v = N.get(f"{c[0]:.1f},{c[2]:.1f}"); m.update({i: v} if v is not None else {})
    move(e, m)
def save(f, fn):
    b = raw(f); n = struct.unpack("<I", b[12:16])[0]; js = json.loads(b[20:20 + n]); rest = b[20 + n:]; fn(js["scenes"][0]["extras"]); j = json.dumps(js, separators=(",", ":"), ensure_ascii=False).encode(); j += b" " * ((4 - len(j) % 4) % 4)
    out = struct.pack("<4sII", b"glTF", 2, 20 + len(j) + len(rest)) + struct.pack("<I4s", len(j), b"JSON") + j + rest; import gzip; z = open(f, "rb").read(2) == b"\x1f\x8b"; open(f, "wb").write(gzip.compress(out, 9) if z else out)
if __name__ == "__main__": main()
