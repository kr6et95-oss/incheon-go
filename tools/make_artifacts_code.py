"""유물 진열장 모형 두 점을 코드로 만듭니다 (AI 생성 아님, 2026-12-13).

예전 모형(Tripo)이 실제 유물과 달라서 다시 만들었어요.

1) royal-book — 외규장각 어람용 의궤 (임금이 보던 의궤)
   생김새 (국립중앙박물관 '외규장각 의궤' 설명·사진 참고, 파일에 넣지 않음):
   - 크기 약 34 × 47 cm, 두께 약 3 cm. 표지는 초록 비단(구름무늬), 책을 묶은 쪽이 '오른쪽'(우리 옛 책).
   - 묶은 쪽을 놋쇠 띠(변철)로 감싸고, 국화 모양 놋쇠 장식(국화동) 다섯 개를 박았어요.
   - 앞표지 왼쪽 위에 제목 종이(제첨)를 붙였어요 — 글자는 넣지 않아요.
   - 두꺼운 한지 책장. 여러 권이 한 질이라 두 권을 살짝 엇갈리게 쌓았어요.
2) mokgan — 계양산성 『논어』 목간
   생김새 (계양산성 발굴 보고·박물관 설명 참고): 단면이 오각형인 긴 나무 막대(다면 목간, 觚) 한 점,
   길이 약 14 cm, 굵기 약 2 cm. 여러 면에 먹으로 쓴 글씨(여기서는 알아볼 수 없는 획)와 부러진 끝.

사용: python tools/make_artifacts_code.py assets/artifacts
"""
import json, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbkit import Mesh, hexcol, mix, _pack, _write_packed
from figures import loft, flat, tube
from glbread import read_glb

rng = np.random.default_rng(7)


def tone(c, k=0.05):
    return np.clip(np.asarray(c) * (1 + rng.uniform(-k, k)), 0, 1)


def set_material(path, mesh_index, name, metallic, rough):
    js, bin_ = read_glb(path)
    js["materials"].append({"name": name, "doubleSided": True,
                            "pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": metallic, "roughnessFactor": rough}})
    for prim in js["meshes"][mesh_index]["primitives"]:
        prim["material"] = len(js["materials"]) - 1
    jb = json.dumps(js, separators=(",", ":")).encode(); jb += b" " * ((4 - len(jb) % 4) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(jb) + len(bin_)))
        f.write(struct.pack("<I4s", len(jb), b"JSON")); f.write(jb)
        f.write(struct.pack("<I4s", len(bin_), b"BIN" + bytes(1))); f.write(bin_)


def save(path, name, meshes):
    packs = [_pack(m, f"{name} {i}") for i, m in enumerate(meshes)]
    nodes = [{"name": f"{name} {i}", "mesh": i, "translation": pk[4].tolist(), "scale": [pk[5]] * 3} for i, pk in enumerate(packs)]
    _write_packed(path, name, packs, nodes, list(range(len(packs))))
    for i, pk in enumerate(packs):
        print(name, i, "tris", sum(len(g) for g in pk[2]), "size", np.round(pk[6], 3))


# ───────────────────────── 의궤 ─────────────────────────
SILK = hexcol("#3c6a4b"); SILK_HI = hexcol("#447352"); SILK_DK = hexcol("#345e44")
PAPER = hexcol("#eee3c6"); PAPER_DK = hexcol("#d8caa4"); SLIP = hexcol("#f3ecda")
BRASS = hexcol("#a27b34"); BRASS_DK = hexcol("#7a5b24"); BRASS_HI = hexcol("#bd964a")


def xf(P, yaw, off):
    """점들을 y 축으로 yaw 만큼 돌리고 off 만큼 옮겨요."""
    co, si = np.cos(yaw), np.sin(yaw); P = np.asarray(P, float).copy()
    X = P[:, 0] * co + P[:, 2] * si; Z = -P[:, 0] * si + P[:, 2] * co
    P[:, 0], P[:, 2] = X + off[0], Z + off[2]; P[:, 1] += off[1]
    return P


def merge(dst, src, yaw=0.0, off=(0, 0, 0)):
    n = len(dst.p); P = xf(src.p, yaw, off) if len(src.p) else []
    dst.p += [p for p in P]; dst.c += list(src.c); dst.i += [i + n for i in src.i]


def chrysanthemum(m, c, r, up=1.0):
    """국화동: 꽃잎 열두 장이 둘린 둥근 놋쇠 장식 + 가운데 못머리."""
    cx, cy, cz = c; s = up
    n = 12
    for k in range(n):                                                         # 꽃잎 (끝이 둥근 납작한 잎)
        a = 2 * np.pi * k / n; d = np.array([np.cos(a), 0, np.sin(a)]); t = np.array([-np.sin(a), 0, np.cos(a)])
        pts = []
        for q in np.linspace(-1, 1, 7):
            w = np.sqrt(max(0.0, 1 - q * q))
            pts.append(np.array([cx, cy, cz]) + d * (r * (0.55 + 0.45 * (q + 1) / 2)) + t * (r * 0.17 * w * (1 if q < 1 else 0)))
        ring = [np.array([cx, cy, cz]) + d * r * 0.45 + t * r * 0.16, *pts[1:-1], np.array([cx, cy, cz]) + d * r * 0.45 - t * r * 0.16]
        top = [p + np.array([0, s * r * 0.12, 0]) for p in ring]
        for j in range(len(ring) - 1):
            m.quad(ring[j], ring[j + 1], top[j + 1], top[j], BRASS_DK)
        flat(m, top if s > 0 else top[::-1], BRASS if k % 2 else BRASS_HI)
    m.cyl((cx, cz), r * 0.5, r * 0.42, cy, cy + s * r * 0.2, BRASS, seg=20)
    m.cyl((cx, cz), r * 0.2, r * 0.05, cy + s * r * 0.2, cy + s * r * 0.36, BRASS_HI, seg=12)


def cloud(m, x, z, y, s, col):
    """구름무늬 하나: 둥근 덩이 셋 + 꼬리 (표지 위에 아주 얇게)."""
    for dx, dz, r in ((0, 0, 1.0), (0.9, -0.25, 0.75), (-0.85, -0.2, 0.7), (0.15, -0.75, 0.6)):
        m.cyl((x + dx * s, z + dz * s), r * s, r * s, y, y + 0.0003, col, seg=14)
    tube(m, [np.array([x + 1.4 * s, y + 0.0002, z + 0.3 * s]), np.array([x + 2.4 * s, y + 0.0002, z + 0.9 * s]),
             np.array([x + 3.3 * s, y + 0.0002, z + 0.7 * s])], [0.22 * s, 0.16 * s, 0.05 * s], col, n=6)


def uigwe_volume(paper, brass, W=0.34, L=0.47, T=0.03):
    """책 한 권: 묶은 쪽 = +x (오른쪽), 책 머리 = -z. 바닥 y = 0."""
    ct = 0.0028                                                                 # 표지 두께
    # 책장 덩어리 + 앞마구리 줄(한지 층)
    paper.box((-0.002, ct, 0.0), (W - 0.01, T - 2 * ct, L - 0.008), PAPER)
    for k in range(1, 9):
        y = ct + (T - 2 * ct) * k / 9 + rng.uniform(-0.0004, 0.0004)
        paper.box((-W / 2 + 0.003, y, 0.0), (0.0006, 0.0005, L - 0.012), PAPER_DK)            # 앞마구리 (왼쪽 면)
        paper.box((-0.004, y, -L / 2 + 0.0035), (W - 0.02, 0.0005, 0.0006), PAPER_DK)         # 머리
        paper.box((-0.004, y, L / 2 - 0.0035), (W - 0.02, 0.0005, 0.0006), PAPER_DK)          # 밑
    # 앞뒤 표지 (비단)
    for y0 in (0.0, T - ct):
        paper.box((0.0, y0, 0.0), (W, ct, L), SILK)
        for x in (-W / 2, W / 2):                                                               # 닳은 모서리 (조금 밝게)
            paper.box((x * 0.995, y0 - 0.0001, 0.0), (0.003, ct + 0.0002, L + 0.0002), SILK_DK)
    # 구름무늬 (앞표지 위)
    yy = T + 0.00005
    for r_, z in enumerate(np.arange(-L / 2 + 0.022, L / 2 - 0.015, 0.032)):                  # 촘촘한 구름 비단무늬 (은은하게)
        for x in np.arange(-W / 2 + 0.016 + (r_ % 2) * 0.02, W / 2 - 0.04, 0.04):
            if -W / 2 + 0.018 < x < -W / 2 + 0.09 and z < -L / 2 + 0.33:                      # 제첨 자리는 비워요
                continue
            cloud(paper, x + rng.uniform(-0.002, 0.002), z, yy, 0.0036, SILK_HI if (r_ % 2) else SILK_DK)
    # 제첨 (제목 종이, 글자 없음) — 앞표지 왼쪽 위
    paper.box((-W / 2 + 0.052, T, -L / 2 + 0.035 + 0.14), (0.046, 0.0007, 0.28), SLIP)
    paper.box((-W / 2 + 0.052, T + 0.0007, -L / 2 + 0.035 + 0.14), (0.04, 0.0002, 0.272), mix(SLIP, PAPER_DK, 0.15))
    # 변철: 묶은 쪽을 감싼 놋쇠 띠 (앞표지·등·뒤표지)
    bw = 0.03
    brass.box((W / 2 - bw / 2 + 0.0008, T - 0.0002, 0.0), (bw, 0.0012, L - 0.004), BRASS)
    brass.box((W / 2 - bw / 2 + 0.0008, -0.001, 0.0), (bw, 0.0012, L - 0.004), BRASS)
    brass.box((W / 2 + 0.0011, -0.001, 0.0), (0.0022, T + 0.0021, L - 0.004), BRASS_DK)
    for zz in (-L / 2 + 0.002, L / 2 - 0.002):                                                  # 띠 끝 테두리
        brass.box((W / 2 - bw / 2 + 0.0008, T + 0.0009, zz - np.sign(zz) * 0.002), (bw, 0.0005, 0.004), BRASS_HI)
    for z in np.linspace(-L / 2 + 0.045, L / 2 - 0.045, 5):                                     # 국화동 다섯 개 (앞뒤)
        chrysanthemum(brass, (W / 2 - 0.014, T + 0.001, z), 0.0105, 1.0)
        chrysanthemum(brass, (W / 2 - 0.014, -0.001, z), 0.0105, -1.0)


def royal_book(path):
    paper, brass = Mesh(), Mesh()
    p1, b1 = Mesh(), Mesh(); uigwe_volume(p1, b1)
    p2, b2 = Mesh(), Mesh(); uigwe_volume(p2, b2)
    merge(paper, p1); merge(brass, b1)
    merge(paper, p2, yaw=np.radians(-9), off=(-0.012, 0.0302, 0.018)); merge(brass, b2, yaw=np.radians(-9), off=(-0.012, 0.0302, 0.018))
    save(path, "royal-book", [paper, brass])
    set_material(path, 1, "brass", 0.75, 0.38)


# ───────────────────────── 목간 ─────────────────────────
WOOD = hexcol("#6a5137"); WOOD_DK = hexcol("#4a3826"); WOOD_LT = hexcol("#8a6c4a"); INK = hexcol("#1f1914")


def mokgan(path):
    m = Mesh()
    Lg = 0.138; R = 0.0105; N = 5; ch = 0.12                                     # 길이·바깥 반지름·면 수·모서리 깎임
    S = np.linspace(-Lg / 2, Lg / 2, 70)
    def scale(s): return 1 + 0.035 * np.sin(s * 61 + 0.4) + 0.02 * np.sin(s * 143 + 1.3) - 0.06 * max(0, abs(s) / (Lg / 2) - 0.8)
    def bend(s): return np.array([0, 0.0012 * np.sin(s * 22), 0.0008 * np.sin(s * 31 + 1)])
    corner = [2 * np.pi * k / N + np.pi / 2 for k in range(N)]
    def section(s):
        """오각형 단면 (모서리마다 두 점으로 살짝 깎음): (y, z) 평면, 축 = x."""
        out = []
        for k in range(N):
            a = corner[k]; a0, a1 = a - np.pi * 2 / N * ch, a + np.pi * 2 / N * ch
            c = np.array([np.cos(a), np.sin(a)]); p = np.array([np.cos(corner[k - 1]), np.sin(corner[k - 1])]); n_ = np.array([np.cos(corner[(k + 1) % N]), np.sin(corner[(k + 1) % N])])
            out.append(c + (p - c) * ch); out.append(c + (n_ - c) * ch)
        return np.array(out) * R * scale(s)
    rings = []
    end_jit = rng.uniform(-0.0035, 0.0035, (2, 2 * N))
    for i, s in enumerate(S):
        sec = section(s); b = bend(s)
        x = np.full(2 * N, s)
        if i == 0: x = x + end_jit[0] - 0.0012
        if i == len(S) - 1: x = x + end_jit[1] + 0.0012
        rings.append(np.stack([x + b[0], sec[:, 0] + b[1], sec[:, 1] + b[2]], axis=1))
    stripe = rng.uniform(-1, 1, 2 * N)                                         # 나뭇결은 길이 방향 줄무늬
    slow = np.cumsum(rng.uniform(-1, 1, (len(S), 2 * N)), axis=0); slow = slow / (np.abs(slow).max() + 1e-9)
    def col(a, j):
        g = 0.5 + stripe[j] * 0.22 + slow[a, j] * 0.18
        c = mix(WOOD_DK, WOOD_LT, np.clip(g, 0, 1) * 0.7)
        edge = 1.0 if j % 2 == 0 else 0.0                                       # 모서리 깎인 면은 조금 밝게 (닳음)
        c = mix(c, WOOD_LT, 0.15 * edge)
        end = max(0, abs(S[a]) / (Lg / 2) - 0.9) * 6                              # 부러진 끝은 어둡게
        return mix(c, WOOD_DK, min(0.6, end))
    loft(m, rings, col)
    for r_ in (rings[0], rings[-1]):                                            # 부러진 끝면 (거친 섬유)
        c0 = r_.mean(axis=0)
        for j in range(len(r_)):
            p = c0 + (r_[j] - c0) * 0.55 + np.array([rng.uniform(-0.002, 0.002), 0, 0])
            m.tri(r_[j], r_[(j + 1) % len(r_)], p, mix(WOOD_DK, WOOD, rng.uniform(0, 0.5)))
            m.tri(p, r_[(j + 1) % len(r_)], c0 + np.array([np.sign(c0[0]) * 0.0015, 0, 0]), mix(WOOD_DK, WOOD_LT, rng.uniform(0, 0.4)))
    # 먹글씨: 다섯 면 가운데 네 면에 세로 한 줄씩 (알아볼 수 없는 획)
    for k in range(N - 1):
        c0 = np.array([np.cos(corner[k]), np.sin(corner[k])]); c1 = np.array([np.cos(corner[(k + 1) % N]), np.sin(corner[(k + 1) % N])])
        mid = (c0 + c1) / 2; tan = (c1 - c0) / np.linalg.norm(c1 - c0); nrm = mid / np.linalg.norm(mid)
        half = np.linalg.norm(c1 - c0) / 2 * (1 - ch) * 0.7
        s = -Lg / 2 + 0.012 + rng.uniform(0, 0.006)
        while s < Lg / 2 - 0.012:
            hgt = rng.uniform(0.0055, 0.0085)
            if rng.random() < 0.12: s += hgt; continue                           # 지워진 자리
            fade = rng.uniform(0.0, 0.45)
            ink = mix(INK, WOOD_DK, fade)
            for _ in range(rng.integers(3, 7)):                                  # 한 글자 = 붓획 몇 개 (가운데 굵고 끝이 가는 획)
                kind = rng.random()
                u0 = rng.uniform(-0.6, 0.6) * half * R; v0 = s + rng.uniform(0.15, 0.85) * hgt
                if kind < 0.45: ang, ln = rng.uniform(-0.25, 0.1), rng.uniform(0.5, 1.0) * half * R * 1.4      # 가로획 (살짝 올라감)
                elif kind < 0.8: ang, ln = np.pi / 2 + rng.uniform(-0.12, 0.12), rng.uniform(0.35, 0.75) * hgt  # 세로획
                else: ang, ln = rng.choice([0.75, 2.3]) + rng.uniform(-0.2, 0.2), rng.uniform(0.3, 0.6) * hgt   # 삐침·파임
                wd = rng.uniform(0.0006, 0.001)
                d2 = np.array([np.cos(ang), np.sin(ang)]); n2 = np.array([-d2[1], d2[0]])
                outline = [(-0.5, 0.15), (-0.3, 0.9), (0.2, 1.0), (0.5, 0.25), (0.3, -0.8), (-0.25, -0.9)]
                sc = scale(v0); b = bend(v0)
                base = mid * R * sc * (1 - ch * 0.15) + nrm * 0.00025
                def P(u, v): q = base + tan * u; return np.array([v + b[0], q[0] + b[1], q[1] + b[2]])
                pts = []
                for t, w_ in outline:
                    uv = np.array([u0, v0]) + d2 * t * ln + n2 * w_ * wd / 2
                    pts.append(P(uv[0], uv[1]))
                flat(m, pts, ink)
            s += hgt + rng.uniform(0.0012, 0.0025)
    # 글씨 면이 위로 오게 살짝 돌려서 눕혀요
    P = np.array(m.p, float); a = np.radians(-72 - 36)
    Y = P[:, 1] * np.cos(a) - P[:, 2] * np.sin(a); Z = P[:, 1] * np.sin(a) + P[:, 2] * np.cos(a); P[:, 1], P[:, 2] = Y, Z
    P[:, 1] -= P[:, 1].min()
    m.p = [p for p in P]
    save(path, "mokgan", [m])


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "assets/artifacts"
    royal_book(os.path.join(out, "royal-book.glb"))
    mokgan(os.path.join(out, "mokgan.glb"))
