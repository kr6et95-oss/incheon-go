"""답동성당 '걸어 보기' 안쪽 스테인드글라스 그림을 코드로 그립니다. (AI 생성 아님, 2026-12-19 두 번째 판)

사진을 보고 무늬의 결만 따랐어요 — 똑같이 베끼지 않았어요.
- 신자석 옆 높은 아치 창(1.7 × 4.66 m): 굽이치는 띠를 따라 잘게 쪼갠 파랑·노랑·주황·자주 조각, 굵은 납선, 두른 옷을 입은 사람 모양, 쇠 창살
- 제단 뒤 좁고 긴 창(0.66 × 4.2 m): 파랑 · 빨강 · 노랑 테 안에 흰 유리 격자와 작은 네모꽃 무늬가 일곱 칸
- 둥근 창: 가운데 꽃과 부채꼴 조각
결과: assets/walk/mural-dapdong.webp (2048×2048, 게임 walk-3d.js 가 'dapdong' 그림판으로 벽에 붙여요). 칸 자리는 CELLS.
사용: python dapdong_glass.py ../assets/walk/mural-dapdong.webp
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W = H = 2048
CELLS = {f"nave{k}": (k * 341, 0, k * 341 + 341, 934) for k in range(6)}              # 이름 → (왼쪽, 위, 오른쪽, 아래) 픽셀
CELLS.update({f"apse{k}": (k * 172, 940, k * 172 + 172, 2048) for k in range(3)})
CELLS["rose"] = (520, 940, 1060, 1480)
CELLS.update({f"ocu{k}": (1064 + (k % 3) * 328, 940 + (k // 3) * 328, 1064 + (k % 3) * 328 + 324, 940 + (k // 3) * 328 + 324) for k in range(4)})


def uv(name):
    """칸의 자리 (왼쪽, 아래, 오른쪽, 위 · 0~1) — walk-3d.js addArt 가 쓰는 순서."""
    a, b, c, d = CELLS[name]; m = 2
    return [round((a + m) / W, 5), round(1 - (d - m) / H, 5), round((c - m) / W, 5), round(1 - (b + m) / H, 5)]


LEAD = np.array([17, 16, 20], float)
BLUES = [(22, 66, 190), (14, 44, 150), (34, 120, 226), (70, 172, 240), (122, 210, 244), (38, 92, 214), (58, 46, 160), (24, 150, 190), (196, 228, 246)]
WARMS = [(250, 196, 44), (246, 152, 30), (232, 92, 28), (206, 38, 34), (252, 224, 110), (255, 240, 176), (168, 26, 60), (240, 120, 52)]
GREENS = [(40, 150, 96), (126, 190, 70), (30, 112, 110), (200, 214, 90)]
PURPS = [(120, 44, 150), (170, 70, 170), (90, 60, 190), (214, 110, 160)]
SKIN = [(240, 206, 164), (232, 188, 140), (250, 224, 190)]
WHITES = [(246, 244, 232), (226, 236, 244), (252, 238, 204), (214, 226, 240)]


def hash2(a, b, s=0.0):
    v = np.sin(a * 127.1 + b * 311.7 + s * 74.7) * 43758.5453; return v - np.floor(v)


def vnoise(x, y, s):
    """부드러운 얼룩 (0~1)."""
    i, j = np.floor(x), np.floor(y); f, g = x - i, y - j; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g)
    return (hash2(i, j, s) * (1 - f) + hash2(i + 1, j, s) * f) * (1 - g) + (hash2(i, j + 1, s) * (1 - f) + hash2(i + 1, j + 1, s) * f) * g


def flow_labels(x, y, centres, seed):
    """여러 중심을 도는 굽은 띠 + 띠마다 다른 간격의 가로 자르기 → 조각 번호. 조각이 물결처럼 흘러요."""
    wx = x + .05 * np.sin(y * 5.1 + seed) + .10 * (vnoise(x * 2.2, y * 2.2, seed) - .5); wy = y + .05 * np.sin(x * 6.3 + seed * 2) + .10 * (vnoise(x * 2.0, y * 2.0, seed + 9) - .5)
    best = None; lab = np.zeros_like(x)
    for n, (cx, cy, rb, st) in enumerate(centres):                              # rb = 힘이 미치는 크기, st = 띠 간격
        d = np.hypot(wx - cx, wy - cy); p = d / rb
        ring = np.floor(d / st + .35 * np.sin(np.arctan2(wy - cy, wx - cx) * 2 + seed)); ang = np.arctan2(wy - cy, wx - cx) + ring * .37 + seed
        q = st * (1.0 + 1.5 * hash2(ring, ring * 0 + n, seed)); seg = np.floor(ang * np.maximum((ring + .5) * st, .12) / q + .22 * (d / st - ring)); l = n * 1e6 + ring * 1000 + seg
        if best is None: best, lab = p, l
        else: m = p < best; best = np.where(m, p, best); lab = np.where(m, l, lab)
    return lab


def polymask(w, h, pts, S=1.0):
    im = Image.new("L", (w, h), 0); ImageDraw.Draw(im).polygon([(a * w, b * w) for a, b in pts], fill=1); return np.asarray(im, bool)


def curve(p0, p1, p2, n=10): return [tuple((1 - t) ** 2 * np.array(p0) + 2 * t * (1 - t) * np.array(p1) + t * t * np.array(p2)) for t in np.linspace(0, 1, n)]


def figure(x, y, cx, top, h, lean=0.0, arms="open"):
    """두른 옷을 입은 사람: 후광·얼굴·옷·팔 영역. 가로 폭을 1 로 본 좌표."""
    u = (x - cx - lean * (y - top)) / h; v = (y - top) / h
    halo = np.hypot(u, v - .115) < .135; face = np.hypot(u / .85, (v - .12)) < .066; hair = (np.hypot(u / .9, v - .105) < .088) & ~face
    wid = np.where(v < .30, .085 + (v - .19) * .75, .165 + (v - .30) * .10 + .012 * np.sin(v * 22)); robe = (v > .185) & (v < 1.0) & (np.abs(u) < wid)
    mantle = robe & ((u > .05 - .10 * (v - .2)) | (u < -.085 + .03 * np.sin(v * 9)))
    if arms == "open": a = (np.abs(v - (.335 - .30 * np.abs(u))) < .036) & (np.abs(u) > .10) & (np.abs(u) < .34); hd = (np.hypot(np.abs(u) - .355, v - .228) < .034)
    elif arms == "up": a = (np.abs(np.abs(u) - (.12 + .55 * (.34 - v) * .55)) < .034) & (v > .02) & (v < .36); hd = np.hypot(np.abs(u) - .225, v - .01) < .034
    else: a = (np.abs(v - (.40 - .35 * np.abs(u - .04))) < .035) & (np.abs(u) < .14) & (v > .30); hd = np.hypot(u - .02, v - .375) < .036
    return dict(halo=halo & ~robe, hair=hair, face=face, robe=robe & ~mantle, mantle=mantle, arm=a, hand=hd)


SCENES = [   # 중심들 · 사람들(가운데, 머리 위, 키, 기울기, 팔, 옷 색, 망토 색) · 따뜻한 빛 자리
    dict(c=[(-.5, .3, 1.1, .145), (1.4, 2.2, 1.0, .15), (.5, 1.5, .7, .12)], f=[(.50, .95, 1.35, .0, "open", WHITES, WARMS[3:8])], warm=(.5, .75, .75), v=1),
    dict(c=[(1.5, .2, 1.2, .15), (-.4, 1.6, .9, .14), (.7, 2.5, .7, .12)], f=[(.36, 1.20, 1.15, .02, "fold", BLUES[:4], WHITES), (.72, 1.45, .95, -.04, "fold", WARMS[1:4], PURPS)], warm=(.55, 1.2, .7), v=2),
    dict(c=[(.5, .55, .8, .12), (-.3, 2.4, 1.0, .15), (1.4, 1.7, .9, .15)], f=[(.50, 1.30, 1.15, .0, "up", WARMS[:3], BLUES[1:4])], warm=(.5, .5, .6), v=3),
    dict(c=[(.2, 2.9, 1.2, .13), (1.3, .6, 1.0, .15), (-.4, .5, .8, .14)], f=[(.40, 1.05, 1.0, .03, "open", WARMS[3:7], WHITES)], warm=(.4, 1.0, .55), v=4),
    dict(c=[(1.2, 1.2, .9, .13), (-.4, .4, 1.0, .15), (.2, 2.7, .9, .13)], f=[(.34, 1.00, 1.2, .03, "fold", PURPS, BLUES[2:5]), (.70, 1.15, 1.1, -.03, "fold", WHITES, WARMS[:3])], warm=(.6, 2.2, .7), v=5),
    dict(c=[(.5, 2.0, .8, .12), (-.5, 1.0, 1.0, .15), (1.5, .8, 1.0, .15)], f=[(.50, .70, 1.45, .0, "up", WHITES, WARMS[:2])], warm=(.5, .9, .9), v=6),
]


def paint(lab, pick, edge=2.2, glow=True, seed=0, mask=None):
    """조각 번호 → 색(조각마다 한 색) + 납선 + 유리 얼룩. pick(조각 가운데 x, y, 난수) → 색."""
    h, w = lab.shape; u, inv = np.unique(lab, return_inverse=True); inv = inv.reshape(-1); n = len(u); yy, xx = np.mgrid[0:h, 0:w]; cnt = np.bincount(inv, minlength=n)
    cx, cy = np.bincount(inv, xx.reshape(-1), n) / cnt, np.bincount(inv, yy.reshape(-1), n) / cnt; r = np.random.default_rng(seed); C = np.array([pick(cx[k], cy[k], r) for k in range(n)], float)
    img = C[inv].reshape(h, w, 3); L = inv.reshape(h, w)
    e = np.zeros((h, w), bool); e[:, 1:] |= L[:, 1:] != L[:, :-1]; e[1:] |= L[1:] != L[:-1]
    ed = np.asarray(Image.fromarray((e * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(edge)), float) / 255; k = np.clip(ed * edge * 2.9, 0, 1)[..., None] ** 1.2
    tex = .90 + .22 * vnoise(xx / 46., yy / 30., seed + 3) + .10 * (vnoise(xx / 9., yy / 7., seed + 5) - .5)
    img = np.clip(img * tex[..., None], 0, 255); return img * (1 - k) + LEAD * k


def nave_window(k, w, h):
    S = 2; w2, h2 = w * S, h * S; sc = SCENES[k]; yy, xx = np.mgrid[0:h2, 0:w2]; x, y = xx / w2, yy / w2; H_ = h2 / w2
    lab = flow_labels(x, y, sc["c"], sc["v"] * 1.7); parts = np.zeros_like(lab, int); info = {}
    for i, (cx, top, hh, lean, arms, robe, mant) in enumerate(sc["f"]):
        F = figure(x, y, cx, top, hh, lean, arms)
        fold = np.floor((x - cx) / .062 + 1.4 * np.sin(y * 4 + i)); tier = np.floor(y / (.17 + .05 * i) + (x - cx) * 2.2)
        for j, (nm, mk) in enumerate(F.items()):
            code = 10 + i * 10 + j; info[code] = (nm, robe, mant); m = mk
            sub = {"robe": fold * 31 + tier, "mantle": fold * 37 + tier * 3, "halo": np.floor(np.arctan2(y - top - .115 * hh, x - cx) * 1.6), "arm": np.floor(x / .07)}.get(nm, 0 * x)
            lab = np.where(m, code * 1e7 + sub, lab); parts = np.where(m, code, parts)
    wx, wy, wr = sc["warm"]
    def pick(px, py, r):
        a, b = px / w2, py / w2; c = parts[min(int(py), h2 - 1), min(int(px), w2 - 1)]
        if c:
            nm, robe, mant = info[c]; P = {"halo": WARMS[:2] + WARMS[4:6], "face": SKIN, "hand": SKIN, "hair": [(120, 62, 30), (160, 92, 40)], "robe": robe, "mantle": mant, "arm": robe}[nm]
        else:
            d = math.hypot((a - wx) / 1.1, (b - wy) / 1.3) / wr; z = r.random(); f = max(0.0, 1.15 - d) * .85 + .10                  # 빛 자리에 가까울수록 노랑·주황
            P = WARMS if z < f else (PURPS if z > .93 else GREENS if z > .87 else BLUES)
            if b > H_ * .80 and r.random() < .35: P = WARMS[:4]
        q = np.array(P[r.integers(len(P))], float); return np.clip(q * r.uniform(.82, 1.14), 0, 255)
    img = paint(lab, pick, 3.4, seed=100 + k)
    for t in (1 / 3, 2 / 3): a = int(w2 * t); img[:, a - 4:a + 5] = LEAD                                                             # 쇠 창살
    for j in range(1, 7): a = int(h2 * j / 7); img[a - 4:a + 5] = LEAD
    b = 12; img[:b] = img[-b:] = LEAD; img[:, :b] = img[:, -b:] = LEAD
    return Image.fromarray(img.astype(np.uint8)).resize((w, h), Image.LANCZOS)


def apse_window(k, w, h):
    """흰 유리 격자 + 네모꽃 + 색 테 (일곱 칸)."""
    S = 3; w2, h2 = w * S, h * S; main = [BLUES[:3], [(206, 34, 36), (178, 24, 34), (226, 70, 40)], [(250, 200, 40), (240, 168, 24), (252, 220, 90)]][k]; alt = [WARMS[3:5] + [(250, 200, 60)], [(250, 190, 50), (246, 220, 120)], [(204, 60, 34), (230, 120, 30)]][k]
    yy, xx = np.mgrid[0:h2, 0:w2]; n = 7; ph = h2 / n; row = np.floor(yy / ph); a = np.abs(xx / w2 - .5) * 2; b = np.abs((yy / ph) % 1 - .5) * 2; asp = ph / w2
    X, Y = a, b * asp; sx = np.sign(xx / w2 - .5); sy = np.sign((yy / ph) % 1 - .5); d1, dm = np.maximum(X, Y), X + Y
    z = np.full(xx.shape, 1.0)                                                                         # 1 흰 바탕
    cell = np.floor(X / .21) * 7 + np.floor(Y / .23) * 3 + 100
    z = np.where(X > .80, 2 + 10 * np.floor(Y / .34), z); z = np.where((X > .60) & (X <= .80), 3 + 10 * np.floor((Y + .1) / .30), z)               # 색 테 두 겹
    z = np.where((z == 1) & (np.abs(dm - .78) < .07), 4 + 10 * np.floor(X / .25), z); z = np.where((X < .60) & (dm < .40), 5, z); z = np.where((d1 < .16), 6, z); z = np.where((X < .60) & (dm < .40) & (d1 >= .16) & (X > Y), 7, z)
    z = np.where((z == 1), cell, z); kind = np.where(z >= 100, 1, z % 10); lab = z * 1e4 + row * 40 + sx * 3 + sy + np.where(kind == 2, 0, 0)
    def pick(px, py, r):
        kd = int(kind[min(int(py), h2 - 1), min(int(px), w2 - 1)]); P = {1: WHITES + [(250, 250, 244)], 2: main, 3: WHITES + main[2:] + alt[-1:], 4: alt, 5: main, 6: alt, 7: WHITES}.get(kd, WHITES); q = np.array(P[r.integers(len(P))], float); return np.clip(q * r.uniform(.88, 1.1), 0, 255)
    img = paint(lab, pick, 2.6, seed=300 + k)
    for j in range(1, n): q = int(ph * j); img[q - 5:q + 6] = LEAD
    img[:, w2 // 2 - 3:w2 // 2 + 4] = LEAD; e = 9; img[:, :e] = img[:, -e:] = LEAD; img[:e] = img[-e:] = LEAD
    return Image.fromarray(img.astype(np.uint8)).resize((w, h), Image.LANCZOS)


def round_window(k, w, h):
    """둥근 창: 가운데 꽃 · 부채꼴 조각 · 색 고리."""
    S = 2; w2, h2 = w * S, h * S; yy, xx = np.mgrid[0:h2, 0:w2]; x, y = xx / w2 - .5, yy / h2 - .5; d, a = np.hypot(x, y) * 2, np.arctan2(y, x); N = [12, 10, 12, 16, 16][k]
    ring = np.digitize(d, [.18, .42, .66, .86, 1.2]); seg = np.floor((a / (2 * math.pi) + .5) * N * np.array([1, .5, 1, 1, 2, 2])[ring] + .5 * (ring % 2)); lab = ring * 1000.0 + seg
    pet = (ring == 2) & (np.abs(((a / (2 * math.pi) * N) % 1) - .5) < .34 - .5 * np.abs(d - .54)); lab = np.where(pet, 9000 + seg, lab)
    sets = [[WARMS[:2], PURPS, WARMS[2:4], BLUES[2:5], [(196, 30, 70), (214, 60, 90)], BLUES[:2]], [WARMS[:2], BLUES[:3], WHITES, BLUES[2:5], WARMS[2:4], WARMS[3:4]], [WARMS[4:6], WARMS[2:4], BLUES[:3], WARMS[:2], PURPS, BLUES[:2]],
            [WARMS[:2], BLUES[2:5], WARMS[3:4], WHITES, BLUES[:3], WARMS[:2]], [WARMS[:2], WARMS[2:4], BLUES[2:5], WHITES, BLUES[:3], PURPS]][k]
    def pick(px, py, r):
        q_ = int(lab[min(int(py), h2 - 1), min(int(px), w2 - 1)] // 1000); dd = math.hypot(px / w2 - .5, py / h2 - .5) * 2; P = WARMS[4:6] + WARMS[:1] if q_ == 9 else sets[int(np.digitize(dd, [.18, .42, .66, .86, 1.2]))] if dd > .05 else sets[0]
        q = np.array(P[r.integers(len(P))], float); return np.clip(q * r.uniform(.86, 1.12), 0, 255)
    img = paint(lab, pick, 3.0, seed=500 + k); return Image.fromarray(img.astype(np.uint8)).resize((w, h), Image.LANCZOS)


def build():
    img = Image.new("RGB", (W, H), tuple(int(v) for v in LEAD))
    for nm, (a, b, c, d) in CELLS.items():
        k = int(nm[-1]) if nm[-1].isdigit() else 4
        img.paste((nave_window if nm.startswith("nave") else apse_window if nm.startswith("apse") else round_window)(k, c - a, d - b), (a, b))
    return img


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "mural-dapdong.webp"
    im = build(); im.save(out, quality=84, method=6)
    print(out, os.path.getsize(out), "bytes")
