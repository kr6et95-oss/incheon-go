"""glbkit 이 법선 없이 저장한 GLB 에 매끈한 법선을 덧붙입니다. (AI 생성 아님, 2026-12-12)

예전 glbkit 모형은 법선이 없어 뷰어가 면마다 평평하게 칠했어요. 그러면
  - 둥근 것(잎 덩이·기둥·언덕)이 각진 다면체처럼 보이고,
  - 그림자를 받는 셰이더가 법선 방향으로 살짝 밀어 보는 계산(normalBias)이 망가져 건물·땅에 해 그림자가 하나도 안 졌어요.
이 도구는 모양·색·노드·재질·extras 는 그대로 두고, 메시마다 glbkit.corner_normals(40° 보다 덜 꺾인 이웃 면끼리 부드럽게)로
법선을 계산해 넣은 뒤 다시 meshopt 로 압축해요. 다시 만들기 오래 걸리는 지도 랜드마크용.

사용: python tools/add_normals_glb.py assets/a/a.glb [...]   → 그 자리에서 바꿔요 (이미 법선이 있으면 건너뜀)
"""
import json, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbread import read_glb, accessor
from glbkit import corner_normals
from meshopt_enc import compress_file


def add_normals(path):
    js, bin_ = read_glb(path)
    if not str(js.get("asset", {}).get("generator", "")).startswith("glbkit.py"):
        print("  skip (glbkit 모형 아님)", path); return False
    if any("NORMAL" in p["attributes"] for m in js["meshes"] for p in m["primitives"]):
        print("  skip (법선 있음)", path); return False
    cache = {}; chunks, views, accessors = [], [], []
    def add_view(b, stride=None, target=34962):
        off = sum(len(x) for x in chunks); n = len(b); b += bytes((4 - len(b) % 4) % 4); chunks.append(b)
        v = {"buffer": 0, "byteOffset": off, "byteLength": n, "target": target}
        if stride: v["byteStride"] = stride
        views.append(v); return len(views) - 1
    t0 = t1 = 0
    for mesh in js["meshes"]:
        prims = mesh["primitives"]
        pa, ca = prims[0]["attributes"]["POSITION"], prims[0]["attributes"].get("COLOR_0")
        assert all(p["attributes"]["POSITION"] == pa and p["attributes"].get("COLOR_0") == ca and p.get("mode", 4) == 4 for p in prims)
        P = accessor(js, bin_, pa, cache); assert P.dtype == np.int16
        C = accessor(js, bin_, ca, cache) if ca is not None else np.full((len(P), 4), 255, np.uint8)
        if C.dtype != np.uint8: C = np.round(np.clip(C, 0, 1) * 255).astype(np.uint8)
        if C.shape[1] == 3: C = np.concatenate([C, np.full((len(C), 1), 255, np.uint8)], 1)
        Is = [accessor(js, bin_, p["indices"], cache).reshape(-1, 3).astype(np.int64) for p in prims]
        I = np.concatenate(Is); t0 += len(I)
        N = corner_normals(P.astype(np.float64)[I])                                   # 눈금이 세 방향 같아서 모형 좌표 그대로 계산해도 돼요
        Nb = np.concatenate([np.round(N.reshape(-1, 3) * 127).astype(np.int8), np.zeros((I.size, 1), np.int8)], 1)
        Q, Cc = P[I.reshape(-1)], C[I.reshape(-1)]
        key = np.concatenate([Q.astype(np.int64) + 32768, Cc.view(np.uint32).astype(np.int64), Nb.view(np.uint32).astype(np.int64)], 1)
        _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1)
        Qu, Cu, Nu = Q[first], Cc[first], Nb[first]; nv = len(Qu); t1 += len(I)
        itype, ict = (np.uint16, 5123) if nv < 65536 else (np.uint32, 5125)
        old_pa = js["accessors"][pa]
        accessors.append({"bufferView": add_view(np.concatenate([Qu, np.zeros((nv, 1), np.int16)], 1).tobytes(), 8), "componentType": 5122,
                          "count": nv, "type": "VEC3", "min": Qu.min(0).tolist(), "max": Qu.max(0).tolist(), **({"normalized": True} if old_pa.get("normalized") else {})})
        accessors.append({"bufferView": add_view(Cu.tobytes(), 4), "componentType": 5121, "normalized": True, "count": nv, "type": "VEC4"})
        accessors.append({"bufferView": add_view(Nu.tobytes(), 4), "componentType": 5120, "normalized": True, "count": nv, "type": "VEC3"})
        npa, nca, nna = len(accessors) - 3, len(accessors) - 2, len(accessors) - 1
        o = 0
        for p, Ip in zip(prims, Is):
            g = inv[o * 3:(o + len(Ip)) * 3]; o += len(Ip)
            b = g.astype(itype).tobytes(); vi = add_view(b, None, 34963)
            accessors.append({"bufferView": vi, "componentType": ict, "count": int(g.size), "type": "SCALAR"})
            p["attributes"] = {"POSITION": npa, "COLOR_0": nca, "NORMAL": nna}; p["indices"] = len(accessors) - 1
    bb = b"".join(chunks)
    js["accessors"], js["bufferViews"], js["buffers"] = accessors, views, [{"byteLength": len(bb)}]
    for k in ("extensionsUsed", "extensionsRequired"):                               # 압축은 아래에서 다시 걸어요
        js[k] = sorted((set(js.get(k, [])) - {"EXT_meshopt_compression"}) | {"KHR_mesh_quantization"})
    js["asset"]["generator"] = "glbkit.py save_small + bake.py + add_normals_glb.py"
    before = os.path.getsize(path)
    jb = json.dumps(js, separators=(",", ":")).encode(); jb += b" " * ((4 - len(jb) % 4) % 4); bb += bytes((4 - len(bb) % 4) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(jb) + len(bb)))
        f.write(struct.pack("<I4s", len(jb), b"JSON")); f.write(jb)
        f.write(struct.pack("<I4s", len(bb), b"BIN" + bytes(1))); f.write(bb)
    compress_file(path, quiet=True)
    print(f"  normals {path}: tris {t0}, {before} -> {os.path.getsize(path)} bytes")
    return True


if __name__ == "__main__":
    for p in sys.argv[1:]:
        add_normals(p)
