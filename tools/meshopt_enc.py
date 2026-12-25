"""코드로 만든 랜드마크 GLB 를 meshopt 방식(EXT_meshopt_compression)으로 압축합니다. (AI 생성 아님, 2026-12-05)

Tripo 모델과 같은 압축 방식이라 게임이 이미 불러오는 MeshoptDecoder 가 그대로 풀어 줍니다.
npm 도구(glTF-Transform)를 쓸 수 없어서 압축 형식을 파이썬으로 직접 씁니다.
  - 꼭짓점: meshoptimizer 'vertex codec v0' (앞 꼭짓점과의 차이를 바이트별로, 16개씩 2/4/8비트로 묶음)
  - 인덱스: meshoptimizer 'index sequence codec' (앞 인덱스와의 차이를 가변 길이 정수로)
압축 전에 꼭짓점 순서를 '처음 쓰이는 순서'로 바꿔 차이 값이 작아지게 합니다(모양은 그대로).

사용: python tools/meshopt_enc.py assets/a/a.glb [...]   → 그 자리에서 압축 (이미 압축된 파일은 건너뜀)
      glbkit.save_small 이 저장할 때 자동으로 부릅니다. 끄려면 환경변수 GLB_MESHOPT=0.
"""
import json, struct, sys
import numpy as np


# ── 꼭짓점 (vertex codec v0) ─────────────────────────────────────────────
def _encode_bytes(buf):
    """길이가 16의 배수인 uint8 배열 하나를 묶음 머리(2비트씩) + 묶음 데이터로 씁니다."""
    G = buf.reshape(-1, 16).astype(np.int32); ng = len(G)
    zero = ~G.any(1)
    s2 = 4 + (G >= 3).sum(1); s4 = 8 + (G >= 15).sum(1)
    mode = np.where(zero, 0, np.where((s2 <= s4) & (s2 < 16), 1, np.where(s4 < 16, 2, 3)))
    e2 = np.minimum(G, 3); p2 = (e2[:, 0::4] << 6) | (e2[:, 1::4] << 4) | (e2[:, 2::4] << 2) | e2[:, 3::4]
    e4 = np.minimum(G, 15); p4 = (e4[:, 0::2] << 4) | e4[:, 1::2]
    head = np.zeros((ng + 3) // 4, np.int32)
    np.bitwise_or.at(head, np.arange(ng) // 4, mode << ((np.arange(ng) % 4) * 2))
    out = [head.astype(np.uint8).tobytes()]
    G8 = G.astype(np.uint8); P2 = p2.astype(np.uint8); P4 = p4.astype(np.uint8)
    for i in np.nonzero(mode)[0]:
        m = mode[i]
        if m == 1: out.append(P2[i].tobytes() + G8[i][G[i] >= 3].tobytes())
        elif m == 2: out.append(P4[i].tobytes() + G8[i][G[i] >= 15].tobytes())
        else: out.append(G8[i].tobytes())
    return b"".join(out)


def encode_vertex_buffer(V):
    """V: (n, stride) uint8, stride 는 4의 배수(≤256)."""
    V = np.ascontiguousarray(V, np.uint8); n, stride = V.shape
    assert stride % 4 == 0 and 0 < stride <= 256 and n > 0
    prev = np.concatenate([V[:1], V[:-1]])
    d = (V.astype(np.int16) - prev.astype(np.int16)).astype(np.int8).astype(np.int16)
    Z = (((d << 1) ^ (d >> 7)) & 0xFF).astype(np.uint8)                    # zigzag
    bs = min((8192 // stride) & ~15, 256)
    out = [bytes([0xA0])]
    for s in range(0, n, bs):
        cnt = min(bs, n - s); pad = (cnt + 15) & ~15
        for k in range(stride):
            buf = np.zeros(pad, np.uint8); buf[:cnt] = Z[s:s + cnt, k]
            out.append(_encode_bytes(buf))
    if stride < 32: out.append(bytes(32 - stride))
    out.append(V[0].tobytes())                                               # 첫 꼭짓점을 끝에
    return b"".join(out)


def encode_oct8(V, bits=8):
    """법선 int8 (x, y, z, w) → meshopt OCTAHEDRAL 필터 입력 (u, v, one, w). bits 비트 팔면체 좌표(7비트면 one = 63).
    meshoptimizer meshopt_encodeFilterOct 와 같은 계산이에요. 풀 때(MeshoptDecoder)는 다시 길이 127 의 법선이 돼요."""
    D = np.ascontiguousarray(V).view(np.int8).reshape(-1, 4).astype(np.float64)
    n = D[:, :3] / 127.0; nl = np.abs(n).sum(1); ns = np.where(nl == 0, 0.0, 1.0 / np.maximum(nl, 1e-12))
    nx, ny, nz = n[:, 0] * ns, n[:, 1] * ns, n[:, 2]
    u = np.where(nz >= 0, nx, (1 - np.abs(ny)) * np.where(nx >= 0, 1.0, -1.0))
    v = np.where(nz >= 0, ny, (1 - np.abs(nx)) * np.where(ny >= 0, 1.0, -1.0))
    sc = (1 << (bits - 1)) - 1
    q = lambda a: np.where(a >= 0, np.floor(a * sc + 0.5), -np.floor(-a * sc + 0.5)).astype(np.int8)
    out = np.stack([q(u), q(v), np.full(len(D), sc, np.int8), D[:, 3].astype(np.int8)], 1)
    return out.view(np.uint8).reshape(V.shape)


# ── 인덱스 (index sequence codec) ────────────────────────────────────────
def encode_index_sequence(I):
    out = bytearray([0xD1]); last = [0, 0]; cur = 0
    for idx in np.asarray(I, np.int64).tolist():
        cd = idx - last[cur]
        if abs(cd) >= 30: cur ^= 1
        dd = (idx - last[cur]) & 0xFFFFFFFF
        sd = dd - (1 << 32) if dd >= 1 << 31 else dd
        v = ((sd << 1) ^ (sd >> 31)) & 0xFFFFFFFF
        v = (v << 1) | cur
        while v >= 0x80: out.append((v & 0x7F) | 0x80); v >>= 7
        out.append(v)
        last[cur] = idx
    out += bytes(4)
    return bytes(out)


# ── glbkit save_small 파일 다시 쓰기 ──────────────────────────────────────
def _read_glb(path):
    from glbread import raw; f = raw(path)
    jl = struct.unpack("<I", f[12:16])[0]; js = json.loads(f[20:20 + jl])
    bl = struct.unpack("<I", f[20 + jl:24 + jl])[0]; bin_ = f[28 + jl:28 + jl + bl]
    return js, bin_


def _write_glb(path, js, bb):
    jb = json.dumps(js, separators=(",", ":")).encode(); jb += b" " * ((4 - len(jb) % 4) % 4)
    bb += bytes((4 - len(bb) % 4) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(jb) + len(bb)))
        f.write(struct.pack("<I4s", len(jb), b"JSON")); f.write(jb)
        f.write(struct.pack("<I4s", len(bb), b"BIN" + bytes(1))); f.write(bb)


def compress_file(path, quiet=False):
    js, bin_ = _read_glb(path)
    if "EXT_meshopt_compression" in js.get("extensionsUsed", []):
        if not quiet: print("  skip (already compressed)", path)
        return None
    acc, views = js["accessors"], js["bufferViews"]
    # 새 버퍼 만들기: buffer 0 = 압축본(GLB BIN), buffer 1 = 풀었을 때 모양(파일에는 없음)
    comp, fb_len, new_views = [], 0, []
    def add(raw, ext):
        nonlocal fb_len
        off = sum(len(c) for c in comp); c = raw + bytes((4 - len(raw) % 4) % 4); comp.append(c)
        v = {"buffer": 1, "byteOffset": fb_len, "byteLength": ext.pop("_len"), **ext.pop("_extra"),
             "extensions": {"EXT_meshopt_compression": {"buffer": 0, "byteOffset": off, "byteLength": len(raw), **ext}}}
        fb_len += (v["byteLength"] + 3) & ~3
        new_views.append(v); return len(new_views) - 1
    for mesh in js["meshes"]:                                                # 메시마다 따로 (움직이는 조각 파일은 메시가 여러 개)
        prims = mesh["primitives"]
        ai = sorted({a for p in prims for a in p["attributes"].values()})
        # 꼭짓점 속성 읽기
        attrs = {}
        nv = acc[ai[0]]["count"]
        for a in ai:
            bv = views[acc[a]["bufferView"]]; st = bv["byteStride"]
            assert acc[a]["count"] == nv and acc[a].get("byteOffset", 0) == 0
            raw = np.frombuffer(bin_, np.uint8, bv["byteLength"], bv.get("byteOffset", 0))
            attrs[a] = raw[:nv * st].reshape(nv, st)
        idx = []
        for p in prims:
            a = acc[p["indices"]]; bv = views[a["bufferView"]]
            dt = np.uint16 if a["componentType"] == 5123 else np.uint32
            idx.append(np.frombuffer(bin_, dt, a["count"], bv.get("byteOffset", 0) + a.get("byteOffset", 0)).astype(np.int64))
        # 꼭짓점 순서를 처음 쓰이는 순서로 (삼각형 순서는 그대로가 가장 작았어요)
        allI = np.concatenate(idx)
        _, first = np.unique(allI, return_index=True)
        used = np.unique(allI)[np.argsort(first)]
        order = np.concatenate([used, np.setdiff1d(np.arange(nv), used)])
        remap = np.empty(nv, np.int64); remap[order] = np.arange(nv)
        normals = {p["attributes"]["NORMAL"] for p in prims if "NORMAL" in p["attributes"]}
        for a in ai:
            V = attrs[a][order]; st = V.shape[1]; flt = {}
            if a in normals and acc[a]["componentType"] == 5120 and st == 4:              # 법선: 팔면체 필터(2026-12-12)로 두 값만 남겨 더 작게
                V = encode_oct8(V); flt = {"filter": "OCTAHEDRAL"}
            acc[a]["bufferView"] = add(encode_vertex_buffer(V), {"_len": nv * st, "_extra": {"byteStride": st, "target": 34962},
                                                                 "byteStride": st, "count": nv, "mode": "ATTRIBUTES", **flt})
            acc[a].pop("byteOffset", None)
        for p, I in zip(prims, idx):
            a = acc[p["indices"]]; isz = 2 if a["componentType"] == 5123 else 4
            a["bufferView"] = add(encode_index_sequence(remap[I]), {"_len": len(I) * isz, "_extra": {"target": 34963},
                                                                     "byteStride": isz, "count": len(I), "mode": "INDICES"})
            a.pop("byteOffset", None)
    # 그림(텍스처)이 GLB 안에 들어 있으면 압축본 뒤에 그대로 붙여 둬요. (예전에는 여기서 그림이 빠져 트라이볼이 맨 모형으로 나왔어요 · 2026-12-10)
    for im in js.get("images", []):
        if "bufferView" not in im: continue
        bv = views[im["bufferView"]]; data = bin_[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]]
        off = sum(len(c) for c in comp); comp.append(bytes(data) + bytes((4 - len(data) % 4) % 4))
        new_views.append({"buffer": 0, "byteOffset": off, "byteLength": len(data)}); im["bufferView"] = len(new_views) - 1
    js["bufferViews"] = new_views
    bb = b"".join(comp)
    js["buffers"] = [{"byteLength": len(bb)}, {"byteLength": fb_len, "extensions": {"EXT_meshopt_compression": {"fallback": True}}}]
    for k in ("extensionsUsed", "extensionsRequired"):
        js[k] = sorted(set(js.get(k, [])) | {"EXT_meshopt_compression"})
    js["asset"]["generator"] = js["asset"].get("generator", "") + " + meshopt_enc.py"
    before = len(open(path, "rb").read())
    _write_glb(path, js, bb)
    after = len(open(path, "rb").read())
    if not quiet: print(f"  meshopt {path}: {before} -> {after} bytes")
    return before, after


if __name__ == "__main__":
    for p in sys.argv[1:]:
        compress_file(p)
