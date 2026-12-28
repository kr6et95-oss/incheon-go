"""이미 구운 동네 모형(*-town.glb, *-hand.glb)의 가게 속 번호를 업종에 맞게 고쳐 써요(2026-12-28). 모양은 그대로, 꼭짓점 자료 _FAS 의 세 번째 값만 바꿔요.
가게 유리 위에 걸린 간판(extras.signs)의 글씨 → 상가정보(real_*.json)의 업종 → 번호. 간판이 없는 칸은 무엇인지 모르는 곳(14).
쓰는 법: python3 shop_inside.py [--dry] 모형.glb …   다 쓴 뒤 pack_glb.mjs 로 다시 꾸려요. 여러 번 돌려도 같아요."""
import collections, glob, json, os, re, struct, sys
import numpy as np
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
def main(path, dry):
    js, b = glbread.read_glb(path); S = [s for s in (js["scenes"][0].get("extras") or {}).get("signs", []) if s.get("t") and s.get("w", 0) > .5]; cache = {}; new = {}; cnt = collections.Counter(); why = collections.Counter(); miss = collections.Counter(); hand = path.endswith("-hand.glb")
    A = np.array([s["at"] for s in S], float).reshape(-1, 3)
    for nd in js["nodes"]:
        if "mesh" not in nd: continue
        T = glbread._node_matrix(nd)
        for p in js["meshes"][nd["mesh"]]["primitives"]:
            fa = p["attributes"].get("_FAS")
            if fa is None: continue
            f = new.get(fa); f = glbread.accessor(js, b, fa, cache).copy() if f is None else f; st = f[:, 0]; kz = f[:, 2] // 8
            sel = np.isin(st, (9, 18)) & ((kz <= 1) if hand else True)
            if not sel.any(): continue
            P = glbread.accessor(js, b, p["attributes"]["POSITION"], cache).astype(float); P = P @ T[:3, :3].T + T[:3, 3]; I = glbread.accessor(js, b, p["indices"], cache).reshape(-1, 3).astype(int); I = I[sel[I].all(1)]
            par = {}
            def root(i):
                while par.setdefault(i, i) != i: par[i] = par[par[i]]; i = par[i]
                return i
            for t in I: r = root(t[0]); par[root(t[1])] = r; par[root(t[2])] = r
            U = collections.defaultdict(list); [U[root(i)].append(i) for i in list(par)]
            for ids in U.values():
                q = P[ids]; c = (q.min(0) + q.max(0)) / 2; top = q[:, 1].max(); h = q[:, [0, 2]] - c[[0, 2]]; far = h[np.argmax((h ** 2).sum(1))]; L = float(np.hypot(*far)); d = far / max(L, 1e-6); k = None
                if len(A):
                    v = A[:, [0, 2]] - c[[0, 2]]; al = np.abs(v @ d); pe = np.abs(v @ np.array([-d[1], d[0]])); hit = np.flatnonzero((pe < (1.2 if hand else .7)) & (al < L + .15) & (A[:, 1] > top - 1.5) & (A[:, 1] < top + 1.6))
                    for i in hit[np.argsort(al[hit])]:
                        k = kind(S[i]["t"]); 
                        if k != K.UNKNOWN: break
                    if len(hit) and k == K.UNKNOWN: miss[S[hit[0]]["t"]] += 1
                    why["간판" if len(hit) else "간판 없음"] += 1
                k = K.UNKNOWN if k is None else k; cnt[k] += 1
                if OUT is not None: t0 = I[0]; w = next(t for t in I if t[0] in ids); n = np.cross(P[w[1]] - P[w[0]], P[w[2]] - P[w[0]]); n /= np.linalg.norm(n); OUT.append([*np.round(c, 2).tolist(), *np.round(n, 3).tolist(), round(2 * L, 2), round(float(q[:, 1].min()), 2), int(k), S[hit[0]]["t"] if len(A) and len(hit) else ""])
                f[ids, 2] = f[ids, 2] % 8 + 8 * (k + 1)
            new[fa] = f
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
