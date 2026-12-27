"""glbkit 이 저장한 GLB(meshopt 압축 포함)를 파이썬으로 다시 읽습니다. (AI 생성 아님, 2026-12-10)

tools/meshopt_enc.py 가 쓰는 두 방식(EXT_meshopt_compression 의 ATTRIBUTES = vertex codec v0, INDICES = index sequence codec,
필터 없음)만 풉니다. 브라우저·npm 없이 map_lod.py(지도용 가벼운 모형)·retile_glb.py(장면 칸 나누기)가 씁니다.

read_triangles(path) → 노드 변환을 모두 적용한 (삼각형 꼭짓점 위치 (n,3,3) float64, 꼭짓점 색 (n,3,4) uint8, 유리·물 재질 여부 (n,) bool, 노드 이름 (n,) 번호, 이름 목록, scene extras)
"""
import json, struct
import numpy as np


def raw(path):
    """파일을 통째로 읽어요. gzip 으로 꾸린 것(tools/pack_glb.mjs)이면 풀어서"""
    f = open(path, "rb").read()
    if f[:2] == b"\x1f\x8b": import gzip; f = gzip.decompress(f)
    return f


def read_glb(path):
    f = raw(path)
    jl = struct.unpack("<I", f[12:16])[0]; js = json.loads(f[20:20 + jl])
    bl = struct.unpack("<I", f[20 + jl:24 + jl])[0]; bin_ = f[28 + jl:28 + jl + bl]
    return js, bin_


# ── meshopt 풀기 ─────────────────────────────────────────────────────────
_T2 = [tuple((b >> s) & 3 for s in (6, 4, 2, 0)) for b in range(256)]
_T4 = [((b >> 4) & 15, b & 15) for b in range(256)]


def _decode_bytes(data, pos, pad):
    """_encode_bytes 의 반대: 16개씩 묶인 바이트 pad 개를 풉니다. (값 목록, 다음 위치)"""
    ng = pad // 16; hl = (ng + 3) // 4
    head = data[pos:pos + hl]; pos += hl
    out = []
    for g in range(ng):
        mode = (head[g >> 2] >> ((g & 3) * 2)) & 3
        if mode == 0:
            out.extend((0,) * 16)
        elif mode == 1:
            v = _T2[data[pos]] + _T2[data[pos + 1]] + _T2[data[pos + 2]] + _T2[data[pos + 3]]; pos += 4
            if 3 in v:
                v = list(v)
                for k in range(16):
                    if v[k] == 3: v[k] = data[pos]; pos += 1
            out.extend(v)
        elif mode == 2:
            v = []
            for k in range(8): v.extend(_T4[data[pos + k]])
            pos += 8
            if 15 in v:
                for k in range(16):
                    if v[k] == 15: v[k] = data[pos]; pos += 1
            out.extend(v)
        else:
            out.extend(data[pos:pos + 16]); pos += 16
    return out, pos


def decode_vertex_buffer(data, count, stride):
    data = bytes(data)
    assert data[0] == 0xA0, "vertex codec v0 만 풀 수 있어요"
    base = np.frombuffer(data[len(data) - stride:], np.uint8).astype(np.int64)
    bs = min((8192 // stride) & ~15, 256)
    out = np.empty((count, stride), np.uint8); pos = 1
    for s in range(0, count, bs):
        cnt = min(bs, count - s); pad = (cnt + 15) & ~15
        Z = np.empty((pad, stride), np.int64)
        for k in range(stride):
            vals, pos = _decode_bytes(data, pos, pad); Z[:, k] = vals
        Z = Z[:cnt]
        d = (Z >> 1) ^ -(Z & 1)                                                    # zigzag 풀기
        V = (np.cumsum(d, 0) + base) & 0xFF
        out[s:s + cnt] = V; base = V[-1]
    return out


def decode_index_sequence(data, count):
    b = np.frombuffer(bytes(data), np.uint8)
    assert b[0] == 0xD1, "index sequence codec 만 풀 수 있어요"
    b = b[1:].astype(np.int64)
    ends = np.nonzero(b < 0x80)[0][:count]                                         # 가변 길이 정수의 끝 바이트
    starts = np.concatenate([[0], ends[:-1] + 1])
    v = np.zeros(count, np.int64); L = ends - starts + 1
    for k in range(int(L.max()) if L.size else 0):                                                  # 7비트씩
        has = L > k
        v[has] |= (b[starts[has] + k] & 0x7F) << (7 * k)
    cur = v & 1; v >>= 1
    v &= 0xFFFFFFFF
    d = (v >> 1) ^ -(v & 1)
    out = np.empty(count, np.int64)
    for c in (0, 1):                                                               # 두 줄기(last[0], last[1])가 따로 이어져요
        m = cur == c; out[m] = np.cumsum(d[m])
    return out & 0xFFFFFFFF


def decode_oct8(V):
    """meshopt OCTAHEDRAL 필터(4바이트) 풀기: (u, v, 1, w) → 정규화된 int8 법선 (x, y, z, w). meshoptimizer decodeFilterOct 와 같은 계산."""
    D = np.ascontiguousarray(V).view(np.int8).reshape(-1, 4).astype(np.float32)
    x, y = D[:, 0].copy(), D[:, 1].copy(); z = D[:, 2] - np.abs(x) - np.abs(y)
    t = np.minimum(z, 0.0); x += np.where(x >= 0, t, -t); y += np.where(y >= 0, t, -t)
    l = np.sqrt(x * x + y * y + z * z); s = 127.0 / np.maximum(l, 1e-9)
    r = lambda a: np.where(a >= 0, (a * s + 0.5).astype(np.int32), (a * s - 0.5).astype(np.int32))
    out = np.stack([r(x), r(y), r(z), D[:, 3].astype(np.int32)], 1).astype(np.int8)
    return out.view(np.uint8).reshape(V.shape)


def view_bytes(js, bin_, vi):
    v = js["bufferViews"][vi]; ex = (v.get("extensions") or {}).get("EXT_meshopt_compression")
    if not ex:
        o = v.get("byteOffset", 0); return bin_[o:o + v["byteLength"]], v.get("byteStride")
    flt = ex.get("filter", "NONE")
    assert flt in ("NONE", "OCTAHEDRAL"), "이 필터가 있는 meshopt 는 아직 못 풀어요"
    src = bin_[ex.get("byteOffset", 0):ex.get("byteOffset", 0) + ex["byteLength"]]
    if ex["mode"] == "ATTRIBUTES":
        V = decode_vertex_buffer(src, ex["count"], ex["byteStride"])
        if flt == "OCTAHEDRAL": V = decode_oct8(V)
        return V.tobytes(), ex["byteStride"]
    if ex["mode"] == "INDICES":
        I = decode_index_sequence(src, ex["count"])
        return I.astype(np.uint16 if ex["byteStride"] == 2 else np.uint32).tobytes(), None
    raise ValueError("TRIANGLES 방식은 아직 못 풀어요")


_DT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
_NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def accessor(js, bin_, ai, cache):
    a = js["accessors"][ai]
    if a["bufferView"] not in cache: cache[a["bufferView"]] = view_bytes(js, bin_, a["bufferView"])
    raw, stride = cache[a["bufferView"]]
    dt = np.dtype(_DT[a["componentType"]]); nc = _NC[a["type"]]; n = a["count"]
    stride = stride or dt.itemsize * nc; off = a.get("byteOffset", 0)
    buf = np.frombuffer(raw, np.uint8)
    rows = np.lib.stride_tricks.as_strided(buf[off:], (n, dt.itemsize * nc), (stride, 1))
    out = np.ascontiguousarray(rows).view(dt).reshape(n, nc)
    if a.get("normalized") and dt.kind in "iu" and a["componentType"] != 5121:
        out = out.astype(np.float64) / np.iinfo(dt).max
    return out


def _node_matrix(n):
    if "matrix" in n: return np.array(n["matrix"], float).reshape(4, 4).T
    T = np.eye(4); T[:3, 3] = n.get("translation", [0, 0, 0])
    x, y, z, w = n.get("rotation", [0, 0, 0, 1])
    R = np.eye(4); R[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                                [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                                [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    S = np.diag(list(n.get("scale", [1, 1, 1])) + [1])
    return T @ R @ S


def read_triangles(path, normals=False):
    """모든 메시 삼각형을 장면 좌표로. 재질 이름이 ' glass' 로 끝나면 유리·물로 봐요(glbkit 재질 1번).
    normals=True 면 모서리 법선(int8, 노드 회전 적용 전 그대로 — glbkit 파일은 회전 없음)도 끝에 하나 더 돌려줘요(없으면 None)."""
    js, bin_ = read_glb(path); cache = {}
    Ts, Cs, Gs, Ns, names, Ws = [], [], [], [], [], []
    def visit(ni, M, label):
        n = js["nodes"][ni]; M = M @ _node_matrix(n); label = n.get("name") or label
        if "mesh" in n:
            for p in js["meshes"][n["mesh"]]["primitives"]:
                assert p.get("mode", 4) == 4
                P = accessor(js, bin_, p["attributes"]["POSITION"], cache).astype(np.float64)
                P = P @ M[:3, :3].T + M[:3, 3]
                if "COLOR_0" in p["attributes"]:
                    C = accessor(js, bin_, p["attributes"]["COLOR_0"], cache)
                    if C.dtype != np.uint8: C = np.round(np.clip(C, 0, 1) * 255).astype(np.uint8)
                    if C.shape[1] == 3: C = np.concatenate([C, np.full((len(C), 1), 255, np.uint8)], 1)
                else:
                    C = np.full((len(P), 4), 255, np.uint8)
                I = accessor(js, bin_, p["indices"], cache).reshape(-1).astype(np.int64) if "indices" in p else np.arange(len(P))
                I = I.reshape(-1, 3)
                mat = js["materials"][p["material"]] if "material" in p else {}
                glass = (mat.get("name") or "").endswith(" glass")   # glbkit: 재질 1번 이름은 "<모형> glass"
                if label not in names: names.append(label)
                if normals:
                    if "NORMAL" in p["attributes"]:
                        a = js["accessors"][p["attributes"]["NORMAL"]]; W = accessor(js, bin_, p["attributes"]["NORMAL"], cache)
                        if W.dtype != np.int8: W = np.round(np.clip(W.astype(np.float64) / (np.iinfo(W.dtype).max if W.dtype.kind in "iu" else 1), -1, 1) * 127).astype(np.int8)
                        Ws.append(W[I])
                    else: Ws.append(None)
                Ts.append(P[I]); Cs.append(C[I]); Gs.append(np.full(len(I), glass)); Ns.append(np.full(len(I), names.index(label)))
        for c in n.get("children", []): visit(c, M, label)
    for r in js["scenes"][js.get("scene", 0)]["nodes"]: visit(r, np.eye(4), "")
    extras = js["scenes"][js.get("scene", 0)].get("extras", {})
    out = (np.concatenate(Ts), np.concatenate(Cs), np.concatenate(Gs), np.concatenate(Ns), names, extras)
    if not normals: return out
    if any(w is None for w in Ws): return out + (None,)
    return out + (np.concatenate(Ws),)
