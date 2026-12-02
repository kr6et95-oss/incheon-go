"""코드로 랜드마크 모델을 만들 때 쓰는 작은 도구 모음. (AI 생성 아님)

좌표는 미터, x = 동쪽, y = 위, z = 남쪽입니다. 그래서 지도의 (동, 북) 은 (x, -z) 가 됩니다.
색은 꼭짓점 색(COLOR_0)으로 넣고, 면은 양면으로 그립니다.
"""
import json, struct
import numpy as np

class Mesh:
    def __init__(self):
        self.p, self.c, self.i = [], [], []

    def tri(self, a, b, c, col):
        n = len(self.p); self.p += [a, b, c]; self.c += [col] * 3; self.i += [n, n + 1, n + 2]

    def quad(self, a, b, c, d, col):
        self.tri(a, b, c, col); self.tri(a, c, d, col)

    def box(self, center, size, col, yaw=0.0, top=None):
        """center=(x, 바닥 y, z), size=(가로, 높이, 세로), yaw=라디안(위에서 볼 때 반시계)."""
        cx, y0, cz = center; w, h, d = size; co, si = np.cos(yaw), np.sin(yaw)
        def P(u, v, y): return np.array([cx + u * co + v * si, y, cz - u * si + v * co])
        k = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
        lo = [P(u, v, y0) for u, v in k]; hi = [P(u, v, y0 + h) for u, v in k]
        for j in range(4):
            self.quad(lo[j], lo[(j + 1) % 4], hi[(j + 1) % 4], hi[j], col)
        self.quad(*hi, top or col); self.quad(*lo, col)

    def prism(self, ring, y0, y1, col, top=None):
        """ring=[(x, z), ...] 볼록한 바닥 모양을 y0~y1 로 세웁니다."""
        n = len(ring); lo = [np.array([x, y0, z]) for x, z in ring]; hi = [np.array([x, y1, z]) for x, z in ring]
        for j in range(n):
            self.quad(lo[j], lo[(j + 1) % n], hi[(j + 1) % n], hi[j], col)
        cx = np.mean(hi, axis=0)
        for j in range(n):
            self.tri(cx, hi[j], hi[(j + 1) % n], top or col)

    def cyl(self, center, r0, r1, y0, y1, col, seg=24, top=None, cap=True):
        cx, cz = center; a = np.linspace(0, 2 * np.pi, seg + 1)
        lo = [np.array([cx + r0 * np.cos(t), y0, cz + r0 * np.sin(t)]) for t in a]
        hi = [np.array([cx + r1 * np.cos(t), y1, cz + r1 * np.sin(t)]) for t in a]
        for j in range(seg):
            self.quad(lo[j], lo[j + 1], hi[j + 1], hi[j], col)
            if cap: self.tri(np.array([cx, y1, cz]), hi[j], hi[j + 1], top or col)

    def beam(self, a, b, w, h, col):
        """a→b 를 잇는 네모 막대. w=가로 두께, h=세로 두께."""
        a, b = np.array(a, float), np.array(b, float); d = b - a; d /= np.linalg.norm(d)
        up = np.array([0, 1.0, 0]) if abs(d[1]) < 0.95 else np.array([1.0, 0, 0])
        s = np.cross(d, up); s /= np.linalg.norm(s); u = np.cross(s, d)
        k = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        A = [a + s * w / 2 * i + u * h / 2 * j for i, j in k]; B = [b + s * w / 2 * i + u * h / 2 * j for i, j in k]
        for j in range(4):
            self.quad(A[j], A[(j + 1) % 4], B[(j + 1) % 4], B[j], col)
        self.quad(*A, col); self.quad(*B, col)

    def save(self, path, name):
        P = np.array(self.p, np.float32); I = np.array(self.i, np.uint32).reshape(-1, 3)
        C = (np.clip(np.array(self.c, float), 0, 1) ** 2.2).astype(np.float32)  # sRGB → 선형
        if C.shape[1] == 3: C = np.concatenate([C, np.ones((len(C), 1), np.float32)], 1)
        n = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        N = np.repeat(n, 3, axis=0).astype(np.float32)  # 삼각형마다 꼭짓점을 따로 쓰므로 그대로 대응
        chunks = [P.tobytes(), N.tobytes(), C.tobytes(), I.tobytes()]
        offs = np.cumsum([0] + [len(c) for c in chunks])
        js = {
            "asset": {"version": "2.0", "generator": "glbkit.py"}, "scene": 0, "scenes": [{"nodes": [0]}],
            "nodes": [{"name": name, "mesh": 0}],
            "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1, "COLOR_0": 2}, "indices": 3, "material": 0}]}],
            "materials": [{"name": name, "doubleSided": True,
                           "pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 0.0, "roughnessFactor": 0.85}}],
            "accessors": [
                {"bufferView": 0, "componentType": 5126, "count": len(P), "type": "VEC3", "min": P.min(0).tolist(), "max": P.max(0).tolist()},
                {"bufferView": 1, "componentType": 5126, "count": len(N), "type": "VEC3"},
                {"bufferView": 2, "componentType": 5126, "count": len(C), "type": "VEC4"},
                {"bufferView": 3, "componentType": 5125, "count": int(I.size), "type": "SCALAR"}],
            "bufferViews": [{"buffer": 0, "byteOffset": int(offs[j]), "byteLength": len(chunks[j]), "target": 34963 if j == 3 else 34962} for j in range(4)],
            "buffers": [{"byteLength": int(offs[4])}],
        }
        jb = json.dumps(js, separators=(",", ":")).encode(); jb += b" " * ((4 - len(jb) % 4) % 4); bb = b"".join(chunks)
        with open(path, "wb") as f:
            f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(jb) + len(bb)))
            f.write(struct.pack("<I4s", len(jb), b"JSON")); f.write(jb)
            f.write(struct.pack("<I4s", len(bb), b"BIN\x00")); f.write(bb)
        print(name, "tris", len(I), "bytes", 28 + len(jb) + len(bb), "size", (P.max(0) - P.min(0)).round(1))

def hexcol(h):
    h = h.lstrip("#"); return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
