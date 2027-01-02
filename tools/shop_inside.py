"""이미 구운 동네 모형(*-town.glb, *-hand.glb)의 가게 속 번호를 업종에 맞게 고쳐 써요(2026-12-28). 모양은 그대로, 꼭짓점 자료 _FAS 의 세 번째 값만 바꿔요.
가게 유리 위에 걸린 간판(extras.signs)의 글씨 → 상가정보(real_*.json)의 업종 → 번호. 간판이 없는 칸은 무엇인지 모르는 곳(14).
쓰는 법: python3 shop_inside.py [--dry] 모형.glb …   다 쓴 뒤 pack_glb.mjs 로 다시 꾸려요. 여러 번 돌려도 같아요."""
import collections, glob, json, math, os, re, struct, sys
import numpy as np
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import glbread, shop_kinds as K
nz = lambda s: re.sub(r"[\s\-·.,:()]", "", s or "").lower()
REAL = {}; OUT = [] if os.environ.get("LIST") else None      # LIST=파일: 칸마다 자리·바라보는 쪽·번호를 적어 둬요(시험 사진용)
for f in glob.glob(os.path.join(HERE, "data", "real_*.json")):
    J = json.load(open(f, encoding="utf-8"))
    for q in (J.get("s", []) if isinstance(J, dict) else []):
        if q[0]: REAL.setdefault(nz(q[0]), (q[1], q[2]))
def kind(t):
    a = nz(t)
    if a in REAL: return K.inside(t, *REAL[a])
    if len(a) > 2:
        c = [v for n, v in REAL.items() if len(n) > 2 and (a in n or n in a)]
        if c: return K.inside(t, *c[0])
    return K.inside(t)
# ── 상가정보로 짚기: 간판을 못 찾은 유리는, 그 유리가 달린 건물 1층에 실제로 있는 업종으로(한 건물에 여럿이면 가까운 가게부터 차례로) ──
def frame(nm):
    """모형 이름 → (건물·가게 자료, 장면 좌표 → 자료 좌표)"""
    s = nm.rsplit("-", 1)[0]; same = lambda x, z: (x, z)
    if s in ("paeru", "baedari", "naedong"): return "harbor", same
    if s == "dapdong": sys.path.insert(0, os.path.join(HERE, "hand")); import dap_frame; return "harbor", dap_frame.I
    if s == "wolmi": return "harbor", lambda x, z: ((x / 88345 + 126.6061084 - 126.618) * 88330, (37.4755 - 37.4763533 + z / 110540) * 110980)
    k = {"ganghwa": "ganghwa_town"}.get(s, s); return (k, same) if os.path.exists(os.path.join(HERE, "data", f"real_{k}.json")) else (None, same)
LAND = {}
def land(key):
    if key not in LAND:
        import shapely
        J = json.load(open(os.path.join(HERE, "data", f"real_{key}.json"), encoding="utf-8")); P = [shapely.Polygon(b[7]).buffer(0) for b in J["b"]]; by = collections.defaultdict(list)
        for q in J["s"]: by[q[6]].append(q)
        LAND[key] = (P, shapely.STRtree(P), by)
    return LAND[key]
def of_building(units, nm):
    import shapely
    key, fr = frame(nm)
    if not key: return collections.Counter()
    P, T, by = land(key); why = collections.Counter(); G = collections.defaultdict(list)
    for u in units:
        x, z = fr(u["c"][0] - u["n"][0] * 1.6, u["c"][2] - u["n"][1] * 1.6); p = shapely.Point(x, z); i = [j for j in T.query(p.buffer(.01)) if P[j].contains(p)] or [j for j in T.query(p.buffer(1.5)) if P[j].distance(p) < 1.5]; u["b"] = int(min(i, key=lambda j: P[j].distance(p))) if i else -1; u["h"] = (x, z)
        if u["b"] >= 0: G[u["b"]].append(u)
    for b, U in G.items():
        y0 = min(u["y0"] for u in U); lo = [q for q in by.get(b, []) if q[3] in ("", "1")]; hi = [q for q in by.get(b, []) if q[3] not in ("", "1")]
        for L, V in ((lo, [u for u in U if u["y0"] < y0 + 2.2]), (hi, [u for u in U if u["y0"] >= y0 + 2.2])):
            used = [u["k"] for u in V if u["k"] is not None]; c = []
            for q in L:
                k = K.inside(*q[:3])
                if k == K.UNKNOWN: continue
                if k in used: used.remove(k); continue                                # 간판으로 이미 찾은 가게
                c.append((q, k))
            grp = []                                                             # 틈 없이 이어진 유리끼리 한 가게
            for u in V:
                if u["k"] is not None or u["s"] and not u.get("loose_s"): continue
                g = next((g for g in grp if any(w["n"] @ u["n"] > .95 and abs((w["c"] - u["c"])[[0, 2]] @ u["n"]) < .3 and abs((w["c"] - u["c"])[[0, 2]] @ u["d"]) - u["L"] - w["L"] < .32 for w in g)), None); (g.append(u) if g is not None else grp.append([u]))
            for g in sorted(grp, key=lambda g: -sum(u["L"] for u in g)):
                if not c: break
                m = np.mean([u["h"] for u in g], 0); q = min(c, key=lambda q: (q[0][4] - m[0]) ** 2 + (q[0][5] - m[1]) ** 2); c.remove(q)
                for u in g: u["k"] = q[1]; u["sid"] = (round(g[0]["c"][0], 1), round(g[0]["c"][2], 1)); u["s"] = u["s"] or "·" + (q[0][0] or q[0][2]); why["건물 자료"] += 1
    return why
def signs_of(path, js):
    """이 모형의 간판과, 같은 장면을 이루는 다른 모형들의 간판(가게 유리와 간판이 다른 파일에 있는 곳이 많아요)"""
    s = os.path.basename(path)[:-4].rsplit("-", 1)[0]; d = os.path.dirname(path); pal = {"paeru": ["chinatown", "chinatown-detail", "chinatown-movers"], "ganghwa": ["ganghwa", "ganghwa-movers"]}.get(s, [s, s + "-movers", s + "-detail"]) + [s + "-town", s + "-hand"]; S = []; seen = set()
    for f in [path] + [os.path.join(d, q + ".glb") for q in pal]:
        if not os.path.exists(f) or os.path.basename(f) in seen: continue
        seen.add(os.path.basename(f))
        if f == path: E = js
        else: b = glbread.raw(f); E = json.loads(b[20:20 + struct.unpack("<I", b[12:16])[0]])
        S += [q for q in (E["scenes"][0].get("extras") or {}).get("signs", []) if q.get("t")]
    f = os.path.join(HERE, "data", f"words_{s}.json")                          # 벽에 글자 모양 그대로 붙인 간판(tools/hand/words.py)
    if os.path.exists(f): S += [{"at": q[:3], "yaw": q[3], "w": q[4], "t": q[5]} for q in json.load(open(f, encoding="utf-8")) if q[5].strip()]
    return S
def words(S):
    """한 글자씩 따로 단 간판(세로 간판·낱글자)을 한 낱말로 이어요"""
    one = []
    for s in S:                                                                  # 앞뒤로 겹쳐 단 같은 글자는 하나로
        if len(s["t"].strip()) == 1 and not any(w["t"] == s["t"] and math.dist(w["at"], s["at"]) < .28 for w in one): one.append(s)
    rest = [s for s in S if len(s["t"].strip()) > 1]; done = set(); out = []
    for i, s in enumerate(one):
        if i in done: continue
        g = [i]; done.add(i); grow = True
        while grow:
            grow = False
            for j, w in enumerate(one):
                if j in done or abs(w.get("yaw", 0) - s.get("yaw", 0)) > .05: continue
                if any(math.dist(w["at"], one[a]["at"]) < 1.7 * max(w["w"], one[a]["w"], .3) for a in g): g.append(j); done.add(j); grow = True
        L = [one[a] for a in g]; P = np.array([w["at"] for w in L], float); r = np.array([math.cos(s.get("yaw", 0)), -math.sin(s.get("yaw", 0))]); al = P[:, [0, 2]] @ r; up = np.ptp(P[:, 1]) > np.ptp(al); o = np.argsort(-P[:, 1] if up else al); out.append({"t": "".join(L[a]["t"].strip() for a in o), "at": P.mean(0).tolist(), "yaw": s.get("yaw", 0), "w": float(np.ptp(al) + s["w"])})
    return rest + out
# 손으로 지은 구역(-hand)에서 번호를 정하지 않고 그냥 둔 값(모두 찻집 5 이거나 비워 둔 값). 이런 칸은 간판을 보고 다시 정하고, 간판도 없으면 모르는 곳(14)으로
LOOSE = {"dapdong-hand": (-1, 0, 5, 14), "baedari-hand": (-1, 0, 5, 14), "wolmi-hand": (-1, 0, 14), "paeru-hand": (-1, 14)}
SOFT = {"dapdong-hand": (4, 7, 9, 11), "baedari-hand": (4, 6, 7), "paeru-hand": (0, 4, 5), "wolmi-hand": (5,)}      # 넉넉히 기본값으로 둔 번호: 간판·건물 자료가 있으면 그것을 따르고, 없으면 그대로
PLAIN = {"wolmi-hand": 13}                                        # 간판도 자료도 없을 때: 박물관·역처럼 가게가 아닌 곳
BROAD = {4: (4, 18, 19, 20, 21, 26, 27), 0: (0, 23, 29), 1: (1, 29), 3: (3, 22, 28), 7: (7, 25, 30), 15: (15, 24)}      # 예전에 넓게 정한 번호 → 간판을 보고 잘게 나눌 수 있는 번호들
def main(path, dry):
    js, b = glbread.read_glb(path); nm = os.path.basename(path)[:-4]; hand = nm.endswith("-hand"); loose = LOOSE.get(nm, (-1, 0)); cache = {}; new = {}; cnt = collections.Counter(); why = collections.Counter(); miss = collections.Counter()
    S = words(signs_of(path, js)); S = [s for s in S if s.get("w", 0) > .35]; A = np.array([s["at"] for s in S], float).reshape(-1, 3); W = np.array([s["w"] for s in S], float); Y = np.array([s.get("yaw", 0) for s in S], float); N = np.c_[np.sin(Y), np.cos(Y)]; units = []
    for nd in js["nodes"]:
        if "mesh" not in nd: continue
        T = glbread._node_matrix(nd)
        for p in js["meshes"][nd["mesh"]]["primitives"]:
            fa = p["attributes"].get("_FAS")
            if fa is None: continue
            f = new.get(fa); f = glbread.accessor(js, b, fa, cache).copy() if f is None else f; new[fa] = f; st = f[:, 0]; sel = np.isin(st, (9, 18))
            if not sel.any(): continue
            P = glbread.accessor(js, b, p["attributes"]["POSITION"], cache).astype(float); P = P @ T[:3, :3].T + T[:3, 3]; I = glbread.accessor(js, b, p["indices"], cache).reshape(-1, 3).astype(int); I = I[sel[I].all(1)]
            n_ = len(P); _, lab = connected_components(coo_matrix((np.ones(len(I) * 2), (np.r_[I[:, 0], I[:, 0]], np.r_[I[:, 1], I[:, 2]])), shape=(n_, n_)), directed=False); o = np.argsort(lab[I[:, 0]], kind="stable"); I = I[o]; L_ = lab[I[:, 0]]
            for t3 in np.split(I, np.flatnonzero(np.diff(L_)) + 1):
                if not len(t3): continue
                ids = np.unique(t3); q = P[ids]; c = (q.min(0) + q.max(0)) / 2; h = q[:, [0, 2]] - c[[0, 2]]; far = h[np.argmax((h ** 2).sum(1))]; L = float(np.hypot(*far)); n = np.cross(P[t3[0][1]] - P[t3[0][0]], P[t3[0][2]] - P[t3[0][0]]); n = n[[0, 2]] / max(1e-9, np.hypot(n[0], n[2])); units.append(dict(fa=fa, ids=ids, c=c, L=L, d=far / max(L, 1e-6), n=n, y0=q[:, 1].min(), y1=q[:, 1].max(), old=int(f[ids[0], 2] // 8) - 1, opt=int(f[ids[0], 3]), cw=float(glbread.accessor(js, b, p["attributes"]["_FAC"], cache)[ids[0], 2]) / 100, k=None, s="", st=int(f[ids[0], 0])))
    # 1) 간판: 같은 쪽을 보고, 유리 바로 위에 걸려 있고, 가로로 겹치는 것 가운데 가장 가까운 것
    for u in units:
        u["fix"] = hand and u["old"] not in loose and not (u["old"] in SOFT.get(nm, ()))
        if not len(A): continue
        v = A[:, [0, 2]] - u["c"][[0, 2]]; al = v @ u["d"]; pe = v @ u["n"]; ov = np.minimum(al + W / 2, u["L"]) - np.maximum(al - W / 2, -u["L"]); dy = A[:, 1] - u["y1"]; h_ = A[:, 1] - u["y0"]; face = N @ u["n"]
        front = (face > .8) & (pe > -.5) & (pe < 1.7) & (ov > np.minimum(W, 2 * u["L"]) * .3) & (h_ > .3) & (dy < 2.3); blade = (np.abs(face) < .5) & (pe > -.3) & (pe < 2.0) & (np.abs(al) < u["L"] + .7) & (h_ > 1.2) & (dy < 2.6); hit = np.flatnonzero(front | blade)
        for i in hit[np.argsort(np.abs(dy[hit] - .35) - ov[hit].clip(0) * .15 + blade[hit] * 1.5)]:
            k = kind(S[i]["t"]); u["s"] = u["s"] or (S[i]["t"] if front[i] else "")
            if k != K.UNKNOWN: u["k"] = k; u["s"] = S[i]["t"]; u["front"] = bool(front[i]); u["sid"] = (round(A[i][0], 1), round(A[i][2], 1)); break
        why["간판" if len(hit) else "간판 없음"] += 1
        if len(hit) and u["k"] is None: miss[S[hit[0]]["t"]] += 1
    # 2) 같은 가게의 옆 칸: 틈 없이 이어진 유리는 같은 가게
    C = np.array([u["c"] for u in units]).reshape(-1, 3)
    for _ in range(3):
        for u in units:
            if u["k"] is not None or u["s"]: continue
            v = C[:, [0, 2]] - u["c"][[0, 2]]; near = [(abs(v[j] @ u["d"]) - u["L"] - w["L"], w) for j, w in enumerate(units) if w is not u and w["k"] is not None and w["n"] @ u["n"] > .95 and abs(v[j] @ u["n"]) < .3 and abs(w["y0"] - u["y0"]) < 1.2]; near = [q for q in near if q[0] < .32]
            if near: w = min(near, key=lambda q: q[0])[1]; u["k"] = w["k"]; u["sid"] = w.get("sid") or (round(w["c"][0], 1), round(w["c"][2], 1)); why["옆 칸"] += 1
    for u in units: u["loose_s"] = u["k"] is None and kind(u["s"]) == K.UNKNOWN      # 간판은 있지만 무슨 가게인지 모르는 이름
    why += of_building(units, nm)
    f_ = os.path.join(HERE, "data", "shop_fix.json"); PIN = json.load(open(f_)).get(nm, []) if os.path.exists(f_) else []      # 거리사진으로 확인한 가게 [x, z, 번호]: 간판·건물 자료보다 먼저
    for u in units:
        for x, z, k in PIN:
            if math.hypot(u["c"][0] - x, u["c"][2] - z) < 1.: u["k"] = k; u["fix"] = False; u["front"] = True
    for u in units:
        k = u["k"]
        if u["fix"] and not (u.get("front") and u["old"] != 13): k = k if k in BROAD.get(u["old"], ()) else u["old"]          # 손으로 정해 둔 가게: 더 잘게 나눌 때만 바꿔요
        elif k is None and hand and u["old"] in SOFT.get(nm, ()): k = PLAIN.get(nm, u["old"])
        k = PLAIN.get(nm, K.UNKNOWN) if k is None else k; cnt[k] += 1; u["k"] = k; f = new[u["fa"]]; f[u["ids"], 2] = f[u["ids"], 2] % 8 + 8 * (k + 1)
        if hand:                                                                 # 씨앗이 모두 같으면 벽 색·등·바닥도 모두 같아져요: 가게마다(같은 간판 밑은 같은 가게) 자리로 정해요
            a = u.get("sid") or (round(u["c"][0], 1), round(u["c"][2], 1)); f[u["ids"], 1] = int(abs(math.sin(a[0] * 12.9898 + a[1] * 78.233) * 43758.5453) % 1 * 250)
            if u["cw"] > 0 and u["opt"] * u["cw"] < 3.3 and u["st"] == 9: f[u["ids"], 3] = min(40, math.ceil(3.5 / u["cw"]))      # 유리가 좁아도 방은 3.5 m 쯤으로(복도처럼 보이지 않게)
        if OUT is not None: OUT.append([*np.round(u["c"], 2).tolist(), round(float(u["n"][0]), 3), 0.0, round(float(u["n"][1]), 3), round(2 * u["L"], 2), round(float(u["y0"]), 2), int(k), u["s"]])
    print(os.path.basename(path), "칸", sum(cnt.values()), dict(why), "속", dict(sorted(cnt.items())), "| 모르는 간판", len(miss), list(miss)[:25])
    if dry or not new: return
    bb = bytearray(b)
    for fa, f in new.items():
        while len(bb) % 4: bb.append(0)
        o = len(bb); bb += np.ascontiguousarray(f.astype(np.uint8)).tobytes(); js["bufferViews"].append({"buffer": 0, "byteOffset": o, "byteLength": len(bb) - o, "byteStride": 4, "target": 34962}); a = js["accessors"][fa]; a["bufferView"] = len(js["bufferViews"]) - 1; a.pop("byteOffset", None)
    while len(bb) % 4: bb.append(0)
    js["buffers"][0]["byteLength"] = len(bb); jb = json.dumps(js, ensure_ascii=False, separators=(",", ":")).encode(); jb += b" " * (-len(jb) % 4)
    open(path, "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(jb) + len(bb)) + struct.pack("<II", len(jb), 0x4E4F534A) + jb + struct.pack("<II", len(bb), 0x004E4942) + bytes(bb))
if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--dry"]; [main(p, "--dry" in sys.argv) for p in a]; OUT is None or json.dump(OUT, open(os.environ["LIST"], "w"), ensure_ascii=False)
