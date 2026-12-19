"""답동성당 '걸어 보기' 안쪽 스테인드글라스 그림을 코드로 그립니다. (AI 생성 아님, 2026-12-19)

사진(위키미디어 공용 Dapdong cathedral 8·9·10·11·12)을 보고 무늬의 결만 따랐어요 — 똑같이 베끼지 않았어요.
- 신자석 옆 높은 아치 창(1:3.5): 파랑·노랑·주황·보라 조각이 비스듬히 갈라지는 현대식 색유리 6가지
- 제단(앱스) 뒤 좁고 긴 창(1:7): 파랑·빨강·노랑 바탕에 마름모·네잎 무늬를 위아래로 쌓은 4가지
- 장미창(8잎), 정면 안쪽의 네잎꽃 격자 창(3×3), 높은 벽의 작은 둥근 창 4가지
결과: assets/walk/mural-dapdong.webp (2048×2048, 게임 walk-3d.js 가 'dapdong' 그림판으로 벽에 붙여요)
칸 자리는 CELLS 에 적고, make_walk_dapdong.py 가 같은 값을 읽어 써요.
사용: python dapdong_glass.py ../assets/walk/mural-dapdong.webp
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W = H = 2048
CELLS = {}                                                     # 이름 → (왼쪽, 위, 오른쪽, 아래) 픽셀
for k in range(6): CELLS[f"nave{k}"] = (k * 256, 0, k * 256 + 256, 896)
for k in range(4): CELLS[f"apse{k}"] = (1536 + k * 128, 0, 1536 + k * 128 + 128, 896)
CELLS["rose"] = (0, 896, 512, 1408)
CELLS["quatre"] = (512, 896, 1024, 1408)
for k in range(4): CELLS[f"oculus{k}"] = (1024 + (k % 2) * 256, 896 + (k // 2) * 256, 1280 + (k % 2) * 256, 1152 + (k // 2) * 256)
CELLS["door"] = (1536, 896, 2048, 1408)                          # 가운데 문 위 반달 창(팀파눔)


def uv(name):
    """칸의 자리 (왼쪽, 아래, 오른쪽, 위 · 0~1) — walk-3d.js addArt 가 쓰는 순서."""
    a, b, c, d = CELLS[name]; m = 3
    return [round((a + m) / W, 4), round(1 - (d - m) / H, 4), round((c - m) / W, 4), round(1 - (b + m) / H, 4)]


LEAD = (38, 36, 40)
rng = np.random.default_rng(1897)


def jitter(col, k=14):
    return tuple(int(max(0, min(255, c + rng.integers(-k, k + 1)))) for c in col)


def glassify(img, box, seed):
    """유리 결: 조각마다 아주 옅은 얼룩과 위쪽이 조금 밝은 빛을 더해요."""
    a, b, c, d = box; w, h = c - a, d - b
    r = np.random.default_rng(seed)
    n = r.normal(0, 1, (h // 8 + 2, w // 8 + 2)).astype(np.float32)
    nimg = Image.fromarray(((n - n.min()) / (np.ptp(n) + 1e-6) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3))
    arr = np.asarray(img.crop(box), np.float32)
    nz = (np.asarray(nimg, np.float32) / 255 - .5) * 26
    yy = np.linspace(1.08, .94, h)[:, None]
    arr[..., :3] = np.clip((arr[..., :3] + nz[..., None]) * yy[..., None], 0, 255)
    img.paste(Image.fromarray(arr.astype(np.uint8), img.mode), box)


def split_poly(poly, depth, r, out):
    """사각형을 비스듬한 선으로 거듭 잘라 조각을 만들어요 (현대식 색유리)."""
    P = np.array(poly)
    span = P.max(0) - P.min(0)
    if depth == 0 or span.min() < 40 or (span.max() < 96 and r.random() < .5):
        out.append(poly); return
    c = P.mean(0) + (r.random(2) - .5) * span * .5
    ang = (math.pi / 2 if span[1] > span[0] * 1.3 else 0) + r.normal(0, .55)   # 긴 쪽을 가로질러 자르되 비스듬히
    d = np.array([math.cos(ang), math.sin(ang)]); nrm = np.array([-d[1], d[0]])
    A, B = [], []
    n = len(P)
    for i in range(n):
        p, q = P[i], P[(i + 1) % n]; sp, sq = (p - c) @ nrm, (q - c) @ nrm
        (A if sp >= 0 else B).append(tuple(p))
        if sp * sq < 0:
            t = sp / (sp - sq); x = tuple(p + (q - p) * t); A.append(x); B.append(x)
    for part in (A, B):
        if len(part) >= 3: split_poly(part, depth - 1, r, out)


THEMES = [   # 창마다 바탕 흐름: (위 색들, 가운데 색들, 아래 색들)
    ([(52, 108, 196), (88, 160, 222), (232, 236, 244)], [(244, 198, 52), (236, 146, 40), (248, 232, 150)], [(66, 92, 180), (120, 64, 150), (40, 140, 160)]),
    ([(246, 214, 72), (250, 244, 200), (236, 160, 48)], [(222, 90, 44), (246, 196, 64), (150, 60, 120)], [(50, 96, 186), (78, 150, 214), (30, 60, 130)]),
    ([(120, 70, 160), (66, 110, 200), (180, 120, 200)], [(70, 170, 200), (240, 240, 236), (246, 206, 70)], [(212, 74, 50), (240, 150, 50), (90, 50, 120)]),
    ([(250, 236, 170), (244, 196, 60), (238, 130, 46)], [(46, 104, 190), (96, 176, 226), (236, 240, 246)], [(40, 130, 110), (60, 90, 170), (246, 200, 70)]),
    ([(60, 120, 205), (140, 190, 236), (248, 224, 110)], [(196, 52, 58), (238, 132, 52), (250, 232, 160)], [(64, 72, 160), (110, 60, 150), (46, 120, 190)]),
    ([(236, 240, 246), (100, 172, 224), (52, 98, 188)], [(250, 214, 70), (230, 120, 48), (140, 70, 150)], [(50, 140, 150), (246, 220, 120), (58, 86, 176)]),
]


def nave_window(img, box, k):
    a, b, c, d = box; w, h = c - a, d - b
    g = ImageDraw.Draw(img)
    g.rectangle(box, fill=LEAD)
    pieces = []; r = np.random.default_rng(200 + k)
    split_poly([(a, b), (c, b), (c, d), (a, d)], 7, r, pieces)
    th = THEMES[k % len(THEMES)]
    ray = r.uniform(.25, .75)                                     # 비스듬히 내려오는 빛줄기(밝은 띠)
    for poly in pieces:
        P = np.array(poly); cx, cy = P.mean(0); u = (cx - a) / w; v = (cy - b) / h
        band = th[0] if v < .36 else th[1] if v < .68 else th[2]
        if abs((u - ray) - (v - .5) * .35) < .09: band = [(250, 246, 220), (248, 226, 140), (236, 240, 246)]
        col = jitter(band[r.integers(len(band))], 16)
        g.polygon([tuple(q) for q in poly], fill=col, outline=LEAD)
    for x in (a + w // 3, a + 2 * w // 3): g.line([(x, b), (x, d)], fill=(30, 30, 34), width=3)   # 쇠살(창틀)
    for y in range(b + h // 6, d, h // 6): g.line([(a, y), (c, y)], fill=(30, 30, 34), width=3)
    glassify(img, box, 300 + k)


def apse_window(img, box, k):
    a, b, c, d = box; w, h = c - a, d - b
    g = ImageDraw.Draw(img)
    base = [(48, 92, 190), (196, 44, 52), (238, 196, 50), (52, 92, 186)][k]
    edge = [(236, 196, 60), (238, 236, 226), (196, 48, 52), (196, 48, 52)][k]
    g.rectangle(box, fill=LEAD)
    g.rectangle((a + 6, b + 6, c - 6, d - 6), fill=jitter(base, 6))
    for y in range(b + 10, d - 10, 18):                            # 가장자리 띠
        for x0 in (a + 8, c - 22):
            g.rectangle((x0, y, x0 + 14, y + 12), fill=jitter(edge, 18), outline=LEAD)
    cell = w - 40; y = b + 18
    while y + cell < d - 14:                                       # 마름모 · 네잎 무늬를 위아래로 쌓아요
        cx, cy, R = (a + c) / 2, y + cell / 2, cell / 2
        g.polygon([(cx, cy - R), (cx + R, cy), (cx, cy + R), (cx - R, cy)], fill=jitter((244, 240, 226), 10), outline=LEAD, width=3)
        for s in range(4):
            ang = s * math.pi / 2; px, py = cx + math.cos(ang) * R * .42, cy + math.sin(ang) * R * .42
            g.ellipse((px - R * .3, py - R * .3, px + R * .3, py + R * .3), fill=jitter(edge if s % 2 else base, 12), outline=LEAD, width=2)
        g.ellipse((cx - R * .2, cy - R * .2, cx + R * .2, cy + R * .2), fill=jitter((236, 120, 40), 10), outline=LEAD, width=2)
        y += cell + 14
    glassify(img, box, 400 + k)


def rose(img, box):
    a, b, c, d = box; cx, cy = (a + c) / 2, (b + d) / 2; R = (c - a) / 2 - 6
    g = ImageDraw.Draw(img)
    g.rectangle(box, fill=(52, 46, 44))
    g.ellipse((cx - R, cy - R, cx + R, cy + R), fill=LEAD)
    for ring, (r0, r1, n, cols) in enumerate(((.78, .98, 24, [(52, 96, 190), (236, 196, 56)]), (.46, .78, 8, [(196, 48, 54), (240, 236, 220)]), (.18, .46, 8, [(244, 200, 64), (60, 140, 200)]))):
        for s in range(n):
            a0, a1 = 2 * math.pi * s / n, 2 * math.pi * (s + 1) / n
            pts = [(cx + R * r0 * math.cos(t), cy + R * r0 * math.sin(t)) for t in np.linspace(a0, a1, 6)] + [(cx + R * r1 * math.cos(t), cy + R * r1 * math.sin(t)) for t in np.linspace(a1, a0, 6)]
            g.polygon(pts, fill=jitter(cols[s % 2], 12), outline=LEAD)
    for s in range(8):                                             # 8잎 돌살(사진 1·5의 별꽃 모양)
        t = 2 * math.pi * s / 8; tx, ty = cx + R * .62 * math.cos(t), cy + R * .62 * math.sin(t)
        g.ellipse((tx - R * .17, ty - R * .17, tx + R * .17, ty + R * .17), outline=(70, 64, 60), width=7)
    g.ellipse((cx - R * .18, cy - R * .18, cx + R * .18, cy + R * .18), fill=jitter((250, 230, 150), 6), outline=LEAD, width=4)
    glassify(img, box, 501)


def quatre_panel(g, x0, y0, x1, y1, base):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; R = min(x1 - x0, y1 - y0) / 2
    g.rectangle((x0, y0, x1, y1), fill=jitter(base, 10), outline=LEAD, width=4)
    g.rectangle((x0 + 10, y0 + 10, x1 - 10, y1 - 10), outline=jitter((244, 196, 50), 10), width=9)
    for s in range(4):
        t = s * math.pi / 2 + math.pi / 4; px, py = cx + math.cos(t) * R * .4, cy + math.sin(t) * R * .4
        g.ellipse((px - R * .36, py - R * .36, px + R * .36, py + R * .36), fill=jitter((244, 240, 226), 8), outline=LEAD, width=3)
        px, py = cx + math.cos(t) * R * .4, cy + math.sin(t) * R * .4
        g.ellipse((px - R * .2, py - R * .2, px + R * .2, py + R * .2), fill=jitter((246, 206, 70), 10), outline=LEAD, width=2)
    g.ellipse((cx - R * .3, cy - R * .3, cx + R * .3, cy + R * .3), fill=jitter((222, 96, 42), 10), outline=LEAD, width=3)
    g.line([(cx - R * .3, cy), (cx + R * .3, cy)], fill=LEAD, width=3); g.line([(cx, cy - R * .3), (cx, cy + R * .3)], fill=LEAD, width=3)
    for s in range(4):                                             # 모서리 갈매기 무늬
        t = s * math.pi / 2; ex, ey = cx + math.cos(t) * R * .88, cy + math.sin(t) * R * .88; nx, ny = -math.sin(t), math.cos(t)
        g.polygon([(ex + nx * R * .16, ey + ny * R * .16), (ex - nx * R * .16, ey - ny * R * .16), (ex - math.cos(t) * R * .2, ey - math.sin(t) * R * .2)], fill=jitter((246, 206, 64), 12), outline=LEAD)


def quatre(img, box):
    a, b, c, d = box; g = ImageDraw.Draw(img); g.rectangle(box, fill=LEAD)
    bases = [(196, 120, 186), (90, 150, 214), (176, 96, 44), (200, 120, 190), (80, 140, 210), (170, 92, 40), (190, 110, 180), (96, 156, 218), (182, 100, 46)]
    s = (c - a) / 3
    for j in range(3):
        for i in range(3): quatre_panel(g, a + i * s + 3, b + j * s + 3, a + (i + 1) * s - 3, b + (j + 1) * s - 3, bases[j * 3 + i])
    glassify(img, box, 601)


def oculus(img, box, k):
    a, b, c, d = box; cx, cy = (a + c) / 2, (b + d) / 2; R = (c - a) / 2 - 4
    g = ImageDraw.Draw(img); g.rectangle(box, fill=(52, 46, 44))
    cols = [[(52, 96, 196), (196, 46, 52), (244, 200, 60), (240, 236, 224)], [(196, 46, 52), (244, 200, 60), (52, 96, 196), (240, 236, 224)],
            [(244, 200, 60), (52, 140, 196), (130, 60, 150), (240, 236, 224)], [(40, 130, 120), (244, 200, 60), (196, 46, 52), (240, 236, 224)]][k]
    for j, f in enumerate((1, .74, .5, .26)):
        g.ellipse((cx - R * f, cy - R * f, cx + R * f, cy + R * f), fill=jitter(cols[j], 8), outline=LEAD, width=4)
    for s in range(12):
        t = 2 * math.pi * s / 12; g.line([(cx + math.cos(t) * R * .26, cy + math.sin(t) * R * .26), (cx + math.cos(t) * R, cy + math.sin(t) * R)], fill=LEAD, width=3)
    glassify(img, box, 700 + k)


def door_lunette(img, box):
    a, b, c, d = box; g = ImageDraw.Draw(img); g.rectangle(box, fill=LEAD)
    cx, cy = (a + c) / 2, d; R = (c - a) / 2 - 6
    for j, (r0, r1, n) in enumerate(((.0, .34, 1), (.34, .68, 6), (.68, 1., 12))):
        for s in range(n):
            a0, a1 = math.pi + math.pi * s / n, math.pi + math.pi * (s + 1) / n
            pts = ([(cx, cy)] if r0 == 0 else [(cx + R * r0 * math.cos(t), cy + R * r0 * math.sin(t)) for t in np.linspace(a0, a1, 8)]) + [(cx + R * r1 * math.cos(t), cy + R * r1 * math.sin(t)) for t in np.linspace(a1, a0, 8)]
            g.polygon(pts, fill=jitter([(246, 214, 90), (52, 100, 196), (196, 50, 56)][j] if s % 2 == 0 else [(246, 214, 90), (90, 160, 220), (240, 200, 70)][j], 12), outline=LEAD)
    glassify(img, box, 801)


def build():
    img = Image.new("RGB", (W, H), LEAD)
    for k in range(6): nave_window(img, CELLS[f"nave{k}"], k)
    for k in range(4): apse_window(img, CELLS[f"apse{k}"], k)
    rose(img, CELLS["rose"]); quatre(img, CELLS["quatre"]); door_lunette(img, CELLS["door"])
    for k in range(4): oculus(img, CELLS[f"oculus{k}"], k)
    return img


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "mural-dapdong.webp"
    im = build(); im.save(out, quality=86, method=6)
    print(out, os.path.getsize(out), "bytes")
