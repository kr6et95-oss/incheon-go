"""한국이민사박물관 안쪽의 전시판 그림을 코드로 그립니다 → assets/walk/mural-em1.webp, mural-em2.webp, tools/data/emigration_art.json (AI 생성 아님, 2026-12-27)

전시판의 제목과 놓인 자리는 박물관 누리집의 온라인 관람(3D VR)과 층별 안내도를 보고 적었어요. 실제 전시 사진·유물 사진·설명글은 옮기지 않았고,
사진 자리에는 새로 그린 갈색 그림(배·사람들·집·밭)을, 설명글 자리에는 글줄 모양만 넣었어요.
"""
import json, math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "assets", "walk"); FD = "/usr/share/fonts/opentype/noto/"
F = lambda s, k="Sans", w="Bold": ImageFont.truetype(f"{FD}Noto{k}CJK-{w}.ttc", int(s), index=1)
SEP = ("#efe4cc", "#cdb994", "#9a8361", "#5d4a35", "#2f251b"); COOL = ("#e8ecee", "#b9c3c8", "#7f8e96", "#46545c", "#1f292f"); S = 2       # 두 배로 그려 한 번에 줄여요
class Sheet:
    def __init__(s, n, W=2048, H=2048): s.n, s.W, s.H = n, W, H; s.im = Image.new("RGB", (W * S, H * S), "#ffffff"); s.d = ImageDraw.Draw(s.im); s.x = s.y = s.row = 0; s.uv = {}
    def at(s, k, w, h):
        if s.x + w > s.W: s.x, s.y, s.row = 0, s.y + s.row + 4, 0
        if s.y + h > s.H: raise SystemExit(f"{s.n} 꽉 참 {k}")
        r = (s.x, s.y, w, h); s.uv[k] = [s.n, round((s.x + 1) / s.W, 5), round(1 - (s.y + h - 1) / s.H, 5), round((s.x + w - 1) / s.W, 5), round(1 - (s.y + 1) / s.H, 5), round(w / h, 3)]; s.x += w + 4; s.row = max(s.row, h); return r
    def save(s): s.im.resize((s.W, s.H), Image.LANCZOS).save(os.path.join(OUT, f"mural-{s.n}.webp"), quality=84, method=6)
class Pic:
    """네모 안에 그리는 작은 그림. 좌표는 0~1"""
    def __init__(p, sh, x, y, w, h, pal=SEP, seed=1): p.x, p.y, p.w, p.h, p.c, p.r = x * S, y * S, w * S, h * S, pal, random.Random(seed); p.im = Image.new("RGB", (int(p.w), int(p.h)), pal[0]); p.d = ImageDraw.Draw(p.im); p.sh = sh
    def P(p, L): return [(a * p.w, b * p.h) for a, b in L]
    def poly(p, L, c): p.d.polygon(p.P(L), fill=p.c[c] if isinstance(c, int) else c)
    def rect(p, a, b, c_, d, c): p.d.rectangle([a * p.w, b * p.h, c_ * p.w, d * p.h], fill=p.c[c] if isinstance(c, int) else c)
    def line(p, L, c, w=1): p.d.line(p.P(L), fill=p.c[c] if isinstance(c, int) else c, width=max(1, int(w * S)))
    def oval(p, x, y, rx, ry, c): p.d.ellipse([(x - rx) * p.w, (y - ry) * p.h, (x + rx) * p.w, (y + ry) * p.h], fill=p.c[c] if isinstance(c, int) else c)
    def sky(p, a=0, b=1, y=.6):
        A, B = (tuple(int(q[i:i + 2], 16) for i in (1, 3, 5)) for q in (p.c[b], p.c[a]))
        for j in range(int(p.h * y)): t = j / (p.h * y); p.d.line([(0, j), (p.w, j)], fill=tuple(int(u * (1 - t) + v * t) for u, v in zip(A, B)))
    def hill(p, y, amp, c, k=3): f = [p.r.uniform(0, 6) for _ in range(3)]; p.poly([(0, 1)] + [(i / 40, y - amp * (math.sin(i / 40 * k + f[0]) * .6 + math.sin(i / 40 * k * 2.3 + f[1]) * .3 + math.sin(i / 40 * k * 5 + f[2]) * .1)) for i in range(41)] + [(1, 1)], c)
    def house(p, x, y, w, c=2, roof=3): h = w * p.w / p.h * .5; p.rect(x, y - h, x + w, y, c); p.poly([(x - w * .12, y - h), (x + w * 1.12, y - h), (x + w * .82, y - h * 1.7), (x + w * .18, y - h * 1.7)], roof); [p.rect(x + w * q, y - h * .7, x + w * (q + .14), y - h * .3, 4) for q in (.15, .43, .71)]
    def boat(p, x, y, L, big=False):
        u = p.w / p.h; p.poly([(x - L / 2, y), (x + L / 2, y - .02 * u * (2 if big else 1)), (x + L * .44, y + L * .1 * u), (x - L * .42, y + L * .1 * u)], 4)
        if big: p.rect(x - L * .2, y - L * .05 * u, x + L * .2, y, 1); p.rect(x - L * .02, y - L * .17 * u, x + L * .04, y - L * .04 * u, 4); [p.line([(x + L * q, y), (x + L * q, y - L * .3 * u)], 4, 1.4) for q in (-.33, .16, .34)]; [p.line([(x - L * .5, y), (x + L * q, y - L * .3 * u)], 3, .6) for q in (-.33, .16)]; p.poly([(x + L * .01, y - L * .18 * u), (x + L * .3, y - L * .33 * u), (x + L * .36, y - L * .26 * u), (x + L * .05, y - L * .17 * u)], 2)
        else: p.line([(x, y), (x, y - L * .8 * u)], 4, 1.2); p.poly([(x + .004, y - L * .78 * u), (x + L * .38, y - L * .12 * u), (x + .004, y - L * .1 * u)], 1)
    def people(p, n, y, s, rows=1, dress=.35, hat=.3, x0=.06, x1=.94):
        for j in range(rows):
            for i in range(n):
                x = x0 + (x1 - x0) * (i + .5 + (j % 2) * .5 - .25) / n + p.r.uniform(-.006, .006); yy = y + j * s * .62; k = s * p.r.uniform(.92, 1.05); u = p.h / p.w; c = p.r.choice((1, 2, 3, 4)); sk = p.r.choice((0, 1)); w = k * .17 * u
                if p.r.random() < dress: p.poly([(x - w * .55, yy - k * .72), (x + w * .55, yy - k * .72), (x + w * 1.35, yy), (x - w * 1.35, yy)], p.r.choice((0, 1)))
                else: p.poly([(x - w * .95, yy - k * .74), (x + w * .95, yy - k * .74), (x + w * .8, yy - k * .38), (x - w * .8, yy - k * .38)], c); p.poly([(x - w * .75, yy - k * .4), (x + w * .75, yy - k * .4), (x + w * .72, yy), (x - w * .72, yy)], min(4, c + 1))
                p.oval(x, yy - k * .86, k * .095 * u, k * .12, sk); p.d.pieslice([(x - k * .1 * u) * p.w, (yy - k * .99) * p.h, (x + k * .1 * u) * p.w, (yy - k * .75) * p.h], 180, 360, fill=p.c[4])
                if p.r.random() < hat: p.rect(x - k * .15 * u, yy - k * .945, x + k * .15 * u, yy - k * .915, 3); p.rect(x - k * .08 * u, yy - k * 1.02, x + k * .08 * u, yy - k * .93, 3)
    def done(p, frame=None):
        n = Image.effect_noise(p.im.size, 14).convert("L"); p.im = Image.blend(p.im, Image.merge("RGB", (n, n, n)), .07); p.sh.im.paste(p.im, (int(p.x), int(p.y))); frame and p.sh.d.rectangle([p.x, p.y, p.x + int(p.w), p.y + int(p.h)], outline=frame, width=2)
def pic(sh, x, y, w, h, kind, seed=1, pal=SEP, frame=None):
    p = Pic(sh, x, y, w, h, pal, seed); r = p.r
    if kind == "harbor":
        p.sky(); p.hill(.5, .12, 1); p.hill(.62, .1, 2, 4); [p.house(r.uniform(0, .95), .66 + r.uniform(-.1, .04), r.uniform(.04, .08), 1, 3) for _ in range(16)]; p.rect(0, .7, 1, 1, 1); [p.line([(r.random(), q), (r.random(), q)], 0, .7) for q in [.72 + .02 * i for i in range(14)]]; [p.boat(r.uniform(.08, .92), r.uniform(.78, .92), r.uniform(.07, .13)) for _ in range(5)]
    elif kind == "ship": p.sky(y=.62); p.hill(.6, .05, 1); p.rect(0, .62, 1, 1, 2); [p.line([(r.random(), q), (r.random(), q)], 1, .8) for q in [.66 + .025 * i for i in range(13)]]; p.boat(.5, .68, .72, True)
    elif kind == "group": p.sky(1, 2, .8); p.house(.08, .62, .84, 2, 3); p.rect(0, .72, 1, 1, 1); p.people(r.choice((7, 8, 9)), .72, .42, 2)
    elif kind == "church": p.sky(y=.8); p.rect(.24, .34, .78, .8, 1); p.poly([(.2, .36), (.82, .36), (.72, .2), (.3, .2)], 3); p.rect(.42, .16, .58, .8, 0); p.poly([(.4, .17), (.6, .17), (.5, .02)], 3); [p.rect(q, .45, q + .05, .66, 3) for q in (.29, .36, .62, .69)]; p.rect(.46, .56, .54, .8, 4); p.rect(0, .8, 1, 1, 2); p.people(8, .97, .2, 1, .5)
    elif kind == "field":
        p.sky(y=.5); p.hill(.46, .07, 1); p.rect(0, .46, 1, 1, 2)
        for _ in range(160): x_, y_ = r.random(), r.uniform(.5, 1.05); k = .1 + .3 * (y_ - .45); p.line([(x_, y_), (x_ + r.uniform(-.02, .02), y_ - k)], 3, 1.5); p.line([(x_, y_ - k * .8), (x_ + r.uniform(-.06, .06), y_ - k * .55)], r.choice((1, 2)), 1.2)
        p.people(4, .98, .46, 1, .1, .9)
    elif kind == "school": p.sky(1, 0, 1); p.rect(0, .7, 1, 1, 2); p.rect(.08, .12, .56, .46, 4); [p.line([(.12, .2 + .07 * i), (.12 + r.uniform(.15, .38), .2 + .07 * i)], 1, 1.2) for i in range(4)]; p.people(6, .74, .34, 1, .5, 0); [p.rect(.06 + .3 * i, .8, .3 + .3 * i, .9, 3) for i in range(3)]; p.people(5, 1.06, .36, 1, .4, 0)
    elif kind == "portrait": p.sky(2, 1, 1); p.people(r.choice((1, 2, 2)), 1.12, .98, 1, .5, .25, .14, .86)
    elif kind == "street": p.sky(y=.7); [p.house(.02 + .19 * i, .66, .17, r.choice((1, 2)), 3) for i in range(5)]; p.rect(0, .66, 1, 1, 1); p.poly([(.34, 1), (.7, 1), (.56, .66), (.48, .66)], 0); p.people(9, .9, .24, 1, .4, .5)
    elif kind == "map":
        p.rect(0, 0, 1, 1, 0); A = [(.3 + .22 * math.cos(t / 14 * 6.283) * (1 + .3 * math.sin(3 * t + seed)), .5 + .4 * math.sin(t / 14 * 6.283) * (1 + .2 * math.cos(2 * t + seed))) for t in range(14)]; p.poly(A, 1); p.line(A + A[:1], 3, 1); B = [(.75 + .18 * math.cos(t / 12 * 6.283) * (1 + .35 * math.sin(2 * t + seed)), .45 + .33 * math.sin(t / 12 * 6.283)) for t in range(12)]; p.poly(B, 1); p.line(B + B[:1], 3, 1)
        for i in range(7): x_, y_ = r.uniform(.12, .9), r.uniform(.15, .85); p.oval(x_, y_, .012, .012 * p.w / p.h, "#b4412e"); p.line([(.35, .5), (x_, y_)], "#b4412e", .8)
    elif kind == "doc":
        p.rect(0, 0, 1, 1, 0); p.d.rectangle([p.w * .05, p.h * .05, p.w * .95, p.h * .95], outline=p.c[3], width=3)
        for i in range(11): x_ = .88 - i * .075; p.line([(x_, .12), (x_, r.uniform(.55, .88))], 3, 2.2) if i % 5 != 4 else None
        p.d.rectangle([p.w * .1, p.h * .66, p.w * .24, p.h * .86], outline="#b03a2c", width=5)
    elif kind == "news": p.rect(0, 0, 1, 1, 0); p.rect(.06, .03, .94, .16, 1); [p.oval(.2 + .2 * i, .095, .05, .045, 4) for i in range(4)]; [p.line([(.93 - i * .037, .2), (.93 - i * .037, .96)], 3, 1.6) for i in range(24)]; [p.line([(.05, q), (.95, q)], 0, 3) for q in (.39, .58, .77)]
    elif kind == "city": p.sky(y=.8); [p.rect(q := i / 13, .8 - r.uniform(.2, .6), q + .07, .8, r.choice((1, 2, 3))) for i in range(13)]; p.rect(0, .8, 1, 1, 2); p.people(10, .98, .2, 1, .3, .2)
    elif kind == "march": p.sky(y=.6); p.hill(.5, .05, 1); p.rect(0, .56, 1, 1, 1); [p.people(12, .7 + .12 * j, .24, 1, .4, .3) for j in range(3)]; [(p.line([(q, .62), (q, .3)], 4, 1.4), p.rect(q, .3, q + .09, .42, 0), p.oval(q + .045, .36, .018, .018 * p.w / p.h, 3)) for q in (.12, .34, .58, .8)]
    p.done(frame)
def lines(sh, x, y, w, n, c="#8d8a86", gap=9, th=2.4, seed=1, ragged=.25):
    r = random.Random(seed); [sh.d.line([(x * S, (y + i * gap) * S), ((x + w * (1 - (r.uniform(.3, .6) if i == n - 1 or i % 6 == 5 else r.uniform(0, ragged * .2)))) * S, (y + i * gap) * S)], fill=c, width=int(th * S)) for i in range(n)]
def text(sh, x, y, t, size, c="#2b2723", k="Sans", w="Bold", anchor="la", maxw=None):
    f = F(size * S, k, w)
    while maxw and sh.d.textlength(t, font=f) > maxw * S and size > 6: size -= .5; f = F(size * S, k, w)
    sh.d.text((x * S, y * S), t, font=f, fill=c, anchor=anchor)
def rect(sh, x, y, w, h, c): sh.d.rectangle([x * S, y * S, (x + w) * S - 1, (y + h) * S - 1], fill=c)
def board(sh, k, w, h, title, en, pics, bg="#dcdad3", band="#5a3f2d", fg="#ffffff", ink="#3a3631", seed=1, nl=9, pal=SEP):
    """제목 띠 + 글줄 + 그림들. pics = [(x, y, w, h, 종류)] (0~1)"""
    x, y, w, h = sh.at(k, w, h); rect(sh, x, y, w, h, bg); th = min(44, h * .13)
    if band: rect(sh, x, y + h * .07, w, th, band); text(sh, x + w * .05, y + h * .07 + th / 2, title, th * .56, fg, "Serif", anchor="lm", maxw=w * .88); en and text(sh, x + w * .05, y + h * .07 + th * 1.32, en, th * .28, ink, w="Regular", anchor="lm", maxw=w * .9)
    else: text(sh, x + w * .06, y + h * .08, title, th * .66, fg, "Serif", maxw=w * .88); en and text(sh, x + w * .06, y + h * .08 + th * .95, en, th * .3, ink, w="Regular", maxw=w * .88)
    y1 = y + h * .07 + th * 1.75; x0, x1 = x + w * .05, x + w * .95; top = min((q[1] for q in pics if q[2] > .5), default=1); n = max(0, min(nl, int((y + h * top - y1 - 6) / 8)))
    if n: lines(sh, x0, y1 + 4, (x1 - x0) * (min((q[0] for q in pics if q[1] < .4), default=1) - .06 if any(q[1] < .4 for q in pics) else 1), n, "#8b867d" if bg[1] in "cdef" else "#c9c4ba", 8, 2.0, seed)
    for i, q in enumerate(pics): pic(sh, x + w * q[0], y + h * q[1], w * q[2], h * q[3], q[4], seed * 7 + i, pal, "#f6f3ea")
def build():
    A, B = Sheet("em1"), Sheet("em2")
    # ── 첫째 장: 2층(연표·제1·제2전시실) ─────────────────────────────────────
    TL = [("1860~1909", "나라를 떠나는 사람들", "#e5ecec", [("1863", "함경도 농민들, 두만강 건너 연해주에 정착"), ("1902. 12", "첫 하와이 이민단, 제물포 출발"), ("1903. 1", "갤릭호, 호놀룰루 도착"), ("1905", "멕시코로 1,033명 이민")], ("harbor", "ship", "group")),
          ("1910~1944", "빼앗긴 나라, 흩어진 사람들", "#dfe6e6", [("1910", "사진 신부, 하와이로 떠나기 시작"), ("1919", "나라 밖 곳곳에서 독립 만세"), ("1921", "멕시코 한인 일부, 쿠바로 다시 이주"), ("1937", "연해주 고려인, 중앙아시아로 강제 이주")], ("march", "portrait", "field")),
          ("1945~1961", "광복과 돌아온 사람들", "#e2d3df", [("1945", "광복, 해외 동포들의 귀국"), ("1948", "대한민국 정부 수립"), ("1950", "6·25 전쟁"), ("1954", "하와이 동포 성금으로 인하공과대학 개교")], ("street", "group", "school")),
          ("1962~현재", "새로운 이민의 시작", "#d5e4e0", [("1962", "해외이주법 제정"), ("1963", "브라질 농업 이민 · 독일로 떠난 광부들"), ("1965", "미국 이민법 개정"), ("2008", "한국이민사박물관 문을 엶")], ("city", "field", "ship"))]
    for i, (t, s_, c, ev, pk) in enumerate(TL):
        x, y, w, h = A.at(f"tl{i}", 508, 250); rect(A, x, y, w, h, "#eef1f0"); rect(A, x, y + 58, w, 78, "#cfd6d4"); rect(A, x, y + 136, w, 114, c); text(A, x + 14, y + 8, t, 27, "#3f4644", "Serif"); text(A, x + 190, y + 20, s_, 15, "#5d6664", "Serif")
        for j, k in enumerate(pk): pic(A, x + 6 + j * 168, y + 60, 164, 74, k, i * 9 + j, COOL if i > 1 else SEP)
        for j, (a, b) in enumerate(ev): text(A, x + 16, y + 146 + j * 25, a, 13, "#2f3634"); text(A, x + 92, y + 146 + j * 25, b, 13, "#3d4442", w="Regular", maxw=400)
    board(A, "sea", 400, 270, "해상 교류의 중심지, 인천", "Center of Maritime Exchange, Incheon", [(.56, .3, .4, .62, "ship"), (.05, .66, .48, .28, "map")], "#dcdad3", seed=2)
    board(A, "open", 400, 270, "국제도시 인천", "International City, Incheon", [(.05, .62, .43, .32, "street"), (.52, .32, .43, .62, "harbor")], "#d3d0c8", "#8a8478", seed=3)
    board(A, "gate", 400, 270, "근대 문화의 수용과 도시의 변화", "Acceptance of Modern Culture and Change of City", [(.05, .3, .28, .3, "church"), (.36, .3, .28, .3, "street"), (.67, .3, .28, .3, "portrait"), (.05, .64, .9, .3, "harbor")], "#d9d6cd", seed=4, nl=0)
    x, y, w, h = A.at("walk", 400, 270); p = Pic(A, x, y, w, h, ("#d9d3c6", "#c6beae", "#9a9080", "#4a443b", "#2c2822"), 5); p.poly([(0, .1), (.2, .25), (.32, .5), (.28, .8), (.4, 1), (0, 1)], 1); p.poly([(.5, 0), (1, 0), (1, 1), (.62, 1), (.56, .72), (.7, .5), (.6, .25)], 1)
    [p.poly([(a, b), (a + .03, b - .06), (a + .045, b - .02), (a + .06, b - .07), (a + .09, b)], 3) for a, b in ((.06, .4), (.12, .72), (.66, .2), (.8, .34), (.86, .66), (.68, .84), (.9, .16))]; [p.line([(q, .3 + .16 * math.sin(q * 7)), (q + .02, .3 + .16 * math.sin(q * 7 + .14))], 3, 1.6) for q in [.02 + .04 * i for i in range(25)]]; p.done()
    for a, b, t in ((96, 60, "병인양요 1866"), (226, 118, "신미양요 1871"), (150, 196, "운요호 사건 1875")): A.d.rounded_rectangle([(x + a) * S, (y + b) * S, (x + a + 124) * S, (y + b + 26) * S], 12 * S, fill="#6d4636"); text(A, x + a + 62, y + b + 13, t, 13, "#fff3e4", anchor="mm")
    x, y, w, h = A.at("pano", 1016, 250); p = Pic(A, x, y, w, h, ("#e9e3d4", "#c4baa6", "#948872", "#564b3c", "#2a241c"), 11); p.sky(y=.4); p.hill(.42, .16, 1, 5); p.hill(.5, .1, 2, 7); p.rect(.27, .11, .30, .2, 0); p.rect(.278, .06, .292, .13, 1); [p.house(p.r.uniform(0, .97), .5 + p.r.uniform(-.09, .24), p.r.uniform(.018, .034), p.r.choice((0, 1)), p.r.choice((2, 3))) for _ in range(190)]
    [p.oval(p.r.random(), .42 + p.r.uniform(-.1, .1), .008, .03, 3) for _ in range(90)]; p.rect(0, .8, 1, 1, 1); p.line([(0, .8), (1, .77)], 0, 2.4); [p.boat(p.r.uniform(.03, .97), p.r.uniform(.86, .95), p.r.uniform(.02, .035)) for _ in range(13)]; p.done()
    x, y, w, h = A.at("notice", 420, 250); rect(A, x, y, w, h, "#e9e4d8"); rect(A, x, y, w, 62, "#6b4a3e"); text(A, x + 18, y + 8, "하와이 이민 모집 공고", 25, "#fff4e6", "Serif"); text(A, x + 18, y + 42, "Notice of Recruitment for Hawaii Emigration", 11, "#e8d6c6", w="Regular"); pic(A, x + 14, y + 74, 150, 164, "doc", 4); text(A, x + 184, y + 76, "고 시", 20, "#3a312a", "Serif"); lines(A, x + 184, y + 112, 214, 13, "#7d756a", 9.6, 2.2, 5)
    board(A, "pass", 300, 330, "당시의 여러 가지 여권", "Various Passports of the Time", [(.07, .3, .86, .4, "doc"), (.07, .74, .4, .22, "doc"), (.53, .74, .4, .22, "doc")], "#e4e1da", "#7a4a34", seed=6, nl=0)
    x, y, w, h = A.at("news", 150, 210); pic(A, x, y, w, h, "news", 3)
    board(A, "emperor", 300, 330, "유민원", "Yuminwon, the Office of Emigration", [(.55, .34, .39, .6, "portrait"), (.07, .7, .42, .24, "doc")], "#e2dfd8", "#6d3a2c", seed=8, nl=14)
    board(A, "agency", 300, 330, "이민 모집", "Recruiting Emigrants", [(.07, .3, .4, .3, "portrait"), (.53, .3, .4, .3, "portrait"), (.07, .66, .86, .28, "street")], "#dedbd3", "#6d3a2c", seed=9, nl=0)
    x, y, w, h = A.at("route", 420, 300); rect(A, x, y, w, h, "#bcd3dc"); p = Pic(A, x, y, w, h, ("#bcd3dc", "#e8e0c9", "#c9bd9d", "#7f7358", "#3d3a30"), 3)
    for L_ in ([(.02, .1), (.18, .06), (.2, .2), (.15, .26), (.19, .36), (.16, .44), (.13, .4), (.08, .5), (.0, .56)], [(.25, .42), (.31, .3), (.37, .18), (.42, .12), (.4, .24), (.35, .36), (.28, .46)], [(.9, .8), (.95, .84), (.92, .9), (.88, .86)]): p.poly(L_, 1); p.line(L_ + L_[:1], 3, 1)
    p.line([(.155, .3), (.2, .42), (.25, .44)], "#c8472f", 3); p.line([(.25, .44), (.33, .42), (.38, .36)], "#c8472f", 3); [p.line([(.38 + .52 * i / 14, .36 + .5 * (i / 14) ** 1.3), (.38 + .52 * (i + .55) / 14, .36 + .5 * ((i + .55) / 14) ** 1.3)], "#c8472f", 3) for i in range(14)]; [p.oval(a, b, .012, .017, "#c8472f") for a, b in ((.155, .3), (.25, .44), (.38, .36), (.9, .86))]; p.done(); text(A, x + 170, y + 14, "1902년 첫 공식 이민의 길", 19, "#25404c", "Serif"); [text(A, x + a, y + b, t, 12, "#2e3b40") for a, b, t in ((18, 84, "제물포"), (84, 142, "나가사키"), (166, 96, "고베 · 요코하마"), (312, 276, "호놀룰루"))]
    board(A, "genkai", 460, 210, "현해환, 제물포를 떠나다", "The Genkai Maru Leaves Jemulpo", [(.44, .3, .53, .64, "ship")], "#d9c7a2", "#7d5d3b", ink="#5a452e", seed=12, nl=12)
    x, y, w, h = A.at("crowd", 330, 210); p = Pic(A, x, y, w, h, SEP, 5); p.sky(y=.45); p.hill(.4, .16, 2, 2); p.rect(0, .42, 1, .56, 1); [p.boat(q, .47, .16, True) for q in (.2, .7)]; p.rect(0, .54, 1, 1, 2); [p.people(20 - 4 * j, .68 + .13 * j, .2 + .05 * j, 1, .5, .5, -.02, 1.02) for j in range(3)]; p.done()
    x, y, w, h = A.at("dep", 620, 150); rect(A, x, y, w, h, "#e39a7f"); text(A, x + 16, y + 14, "64회에 걸친 항해, 7,415명", 28, "#8a4a35", "Serif"); lines(A, x + 16, y + 66, 560, 7, "#b86e55", 10, 2, 3)
    for k, t, en, kinds, bg, bn in (("life", "낯선 환경, 낯선 생활", "Strange Land, Strange Life", ("field", "group"), "#e6cfd2", "#8d3a4a"), ("bride", "사진신부", "Picture Brides", ("portrait", "portrait", "portrait", "portrait"), "#ead5d6", "#8d3a4a"), ("town", "교회의 역할", "Role of Church", ("group", "church"), "#ead5d6", "#8d3a4a")):
        n = len(kinds); board(A, k, 330, 230, t, en, [(.05 + .93 / n * i, .5, .93 / n - .03, .44, q) for i, q in enumerate(kinds)], bg, bn, seed=len(t), nl=5)
    # ── 둘째 장: 제2전시실 뒤쪽·제3·제4전시실·로비 ───────────────────────────────
    x, y, w, h = B.at("hawaii", 900, 330); p = Pic(B, x, y, w, h, ("#cfe4ec", "#a9c9a0", "#6f9a63", "#4a6b3f", "#2f4327"), 7)
    for j in range(int(p.h * .6)): t = j / (p.h * .6); p.d.line([(0, j), (p.w, j)], fill=(int(150 + 70 * t), int(196 + 34 * t), int(222 + 12 * t)))
    p.hill(.5, .12, "#8fb58e", 2); p.hill(.58, .06, "#7aa873", 4); p.rect(0, .62, 1, 1, "#a4553c"); [p.oval(p.r.random(), p.r.uniform(.64, .98), .05, .02, p.r.choice(("#96492f", "#b06347", "#7f9a4c"))) for _ in range(60)]
    p.poly([(.3, .86), (.44, .22), (.6, .86)], "#c9a467"); [p.line([(.44 + (q - .5) * .004, .22), (.3 + .3 * q, .86)], "#a88349", 1) for q in [i / 16 for i in range(17)]]; p.rect(.42, .6, .48, .86, "#6b4f2e"); p.rect(.66, .42, .98, .9, "#c8a862"); [p.line([(.66 + .02 * i, .42), (.66 + .02 * i, .9)], "#a3854a", 1) for i in range(17)]; p.poly([(.63, .43), (1, .43), (1, .32), (.66, .32)], "#9a8f80")
    for tx in (.12, .56, .9):
        p.line([(tx, .8), (tx + .02, .5), (tx + .01, .16)], "#7d6b55", 6); [p.line([(tx + .01, .3), (tx + .01 + .1 * math.cos(a), .3 - .26 * abs(math.sin(a)))], "#7d6b55", 2.4) for a in (.5, .9, 1.4, 1.9, 2.4)]
    for _ in range(14): cx, cy = p.r.uniform(0, .3), p.r.uniform(.5, .72); [p.line([(cx, cy), (cx + .05 * math.cos(a), cy - .1 * math.sin(a))], p.r.choice(("#4f7d3f", "#6a9a4c")), 2) for a in (.3, .8, 1.3, 1.8, 2.4, 2.9)]
    p.done()
    x, y, w, h = B.at("heneq", 900, 330); p = Pic(B, x, y, w, h, SEP, 9)
    for j in range(int(p.h * .5)): t = j / (p.h * .5); p.d.line([(0, j), (p.w, j)], fill=(int(120 + 80 * t), int(182 + 40 * t), int(200 + 24 * t)))
    p.hill(.48, .03, "#8fae7c", 6); p.rect(0, .5, 1, 1, "#b08d5c")
    for j in range(8):
        y_ = .53 + .065 * j; k = .03 + .02 * j
        for i in range(26 - 2 * j): cx = (i + .5 * (j % 2)) / (25 - 2 * j) + p.r.uniform(-.006, .006); [p.line([(cx, y_), (cx + k * .5 * math.cos(a), y_ - k * 1.7 * math.sin(a))], p.r.choice(("#5f8a74", "#7da48a", "#4a7462")), 1 + j * .35) for a in (.25, .65, 1.05, 1.57, 2.1, 2.5, 2.9)]
    p.done()
    board(B, "fuse", 470, 250, "새로운 문화와의 융합", "Fusion with New Culture", [(.52, .28, .45, .3, "group"), (.04, .66, .3, .3, "group"), (.36, .66, .3, .3, "march"), (.68, .66, .28, .3, "city")], "#8fa6b2", "#3f5967", ink="#e8eff2", seed=3, nl=9, pal=COOL)
    board(B, "indep", 260, 330, "미주 한인 사회에서의 독립운동", "Independence Movement in the U.S.", [(.08, .52, .4, .22, "group"), (.52, .52, .4, .22, "march"), (.08, .77, .84, .2, "group")], "#e9e8e4", None, "#4b4640", seed=4, nl=8, pal=COOL); board(B, "indep2", 260, 330, "외교 및 선전 활동 전개", "Diplomacy and Publicity", [(.08, .5, .84, .22, "march"), (.08, .75, .4, .2, "doc"), (.52, .75, .4, .2, "portrait")], "#e9e8e4", None, "#4b4640", seed=5, nl=7, pal=COOL); board(B, "indep3", 260, 330, "독립군 양성", "Training of Independence Military", [(.08, .5, .84, .44, "march")], "#e9e8e4", None, "#4b4640", seed=6, nl=7, pal=COOL)
    for i, (k, t, en, kinds) in enumerate((("mex", "멕시코 한인사", "Koreans' History in Mexico", ("field", "group", "group")), ("cuba", "쿠바 한인사", "Koreans' History in Cuba", ("ship", "group", "field")), ("rus", "러시아 한인사", "Koreans' History in Russia", ("street", "march", "school")), ("chn", "중국 한인사", "Koreans' History in China", ("field", "school", "group")), ("jpn", "일본 한인사", "Koreans' History in Japan", ("city", "group", "school")), ("sak", "사할린 한인사", "Koreans' History in Sakhalin", ("group", "ship", "portrait")), ("lat", "중남미 한인사", "Koreans' History in Latin America", ("ship", "field", "city")), ("ger", "독일 한인사", "Koreans' History in Germany", ("group", "portrait", "city")), ("adopt", "해외 입양과 인천", "Overseas Adoption and Incheon", ("portrait", "school", "ship")))):
        board(B, k, 250, 300, t, en, [(.07, .5, .86, .22, kinds[0]), (.07, .75, .41, .2, kinds[1]), (.52, .75, .41, .2, kinds[2])], "#e6e3db" if k != "sak" else "#5d504a", None, "#4a3a30" if k != "sak" else "#f3ebe0", "#6a625a" if k != "sak" else "#cfc4b8", seed=20 + i, nl=8, pal=COOL if i > 3 else SEP)
    x, y, w, h = B.at("usa", 250, 300); rect(B, x, y, w, h, "#e3d3cf"); text(B, x + 18, y + 20, "미국 본토 곳곳에", 15, "#5a4038", "Serif"); text(B, x + 18, y + 40, "뿌리 내린 한인 사회", 22, "#4a322b", "Serif", maxw=214); lines(B, x + 18, y + 78, 214, 9, "#8d766e", 8, 2, 3); p = Pic(B, x + 18, y + 160, 214, 124, ("#e3d3cf", "#b0603f", "#8d4a30", "#5a3a2c", "#33231c"), 6); p.poly([(.05, .2), (.3, .12), (.62, .16), (.7, .28), (.84, .2), (.97, .1), (.93, .34), (.84, .56), (.86, .84), (.76, .66), (.62, .7), (.52, .86), (.4, .7), (.2, .62), (.08, .5)], 1); [p.line([(.05 + .13 * i, .2), (.08 + .12 * i, .68)], 0, 1) for i in range(1, 7)]; [p.oval(a, b, .014, .024, 0) for a, b in ((.1, .4), (.13, .54), (.62, .36), (.88, .3))]; p.done()
    x, y, w, h = B.at("frames", 500, 180); rect(B, x, y, w, h, "#dedacf"); L_ = [(8, 40, 76, 100, "map"), (92, 12, 110, 74, "group"), (92, 96, 54, 70, "portrait"), (154, 96, 80, 60, "school"), (242, 20, 80, 130, "map"), (330, 10, 70, 56, "group"), (330, 78, 70, 60, "street"), (408, 30, 86, 110, "group")]; [(rect(B, x + a - 4, y + b - 4, c + 8, d + 8, "#b98a55"), rect(B, x + a - 1, y + b - 1, c + 2, d + 2, "#f3efe6"), pic(B, x + a, y + b, c, d, k, i + 3)) for i, (a, b, c, d, k) in enumerate(L_)]
    x, y, w, h = B.at("wphoto", 420, 180); [pic(B, x + 105 * i, y + 90 * j, 105, 90, k, 40 + i + 4 * j, COOL) for j in range(2) for i, k in enumerate((("group", "school", "portrait", "city"), ("march", "group", "street", "group"))[j])]
    x, y, w, h = B.at("names", 560, 110); rect(B, x, y, w, h, "#24282b"); r = random.Random(3); [B.d.line([((x + 6 + i * 5.2) * S, (y + 8) * S), ((x + 6 + i * 5.2) * S, (y + r.uniform(80, 102)) * S)], fill="#9aa3a6", width=3) for i in range(106)]; [rect(B, x, y + q, w, 3, "#24282b") for q in range(8, 104, 9)]
    x, y, w, h = B.at("world", 560, 300); rect(B, x, y, w, h, "#1c3a66"); rect(B, x + 8, y + 40, w - 16, h - 48, "#6fb9e6"); text(B, x + w / 2, y + 21, "대한민국 이민의 출발", 20, "#ffffff", "Serif", anchor="mm"); p = Pic(B, x + 8, y + 40, w - 16, h - 48, ("#6fb9e6", "#dff0f7", "#c4dfea", "#5a8aa6", "#28506b"), 2)
    for L_ in ([(.03, .2), (.1, .1), (.2, .12), (.24, .2), (.2, .3), (.13, .34), (.1, .42), (.05, .36)], [(.09, .46), (.2, .44), (.25, .56), (.2, .8), (.16, .86), (.13, .66)], [(.26, .1), (.4, .06), (.54, .1), (.52, .24), (.47, .3), (.46, .42), (.42, .46), (.39, .38), (.35, .46), (.32, .34), (.26, .3), (.22, .2)], [(.47, .6), (.56, .58), (.59, .68), (.52, .76), (.46, .7)], [(.64, .14), (.78, .08), (.94, .12), (.93, .24), (.86, .34), (.82, .44), (.78, .4), (.72, .3)], [(.82, .48), (.92, .52), (.95, .62), (.88, .84), (.84, .9), (.82, .66)]): p.poly(L_, 1)
    p.oval(.503, .27, .007, .016, "#e0483a"); [p.line([(.503, .27), (a, b)], "#e0483a", 1.6) for a, b in ((.68, .36), (.8, .4), (.86, .68), (.47, .16), (.33, .22), (.12, .2), (.78, .22), (.52, .22))]; p.done()
    x, y, w, h = B.at("info", 300, 420); rect(B, x, y, w, h, "#b9c6bf"); text(B, x + 16, y + 10, "종합 안내", 22, "#2d5b4b", "Serif"); text(B, x + 130, y + 20, "INFORMATION", 11, "#4a6f62")
    for j, (t, n_) in enumerate((("2", 5), ("1", 5), ("B", 3))):
        yy = y + 50 + j * 122; text(B, x + 12, yy, t, 44, "#e3ebe7"); cx, cy = (x + 108) * S, (yy + 58) * S; q = 46 * S; B.d.arc([cx - q, cy - q, cx + q, cy + q], 35, 287, fill="#33463f", width=5); B.d.arc([cx - q * .56, cy - q * .56, cx + q * .56, cy + q * .56], 246, 287, fill="#33463f", width=4); B.d.line([(cx - q * .3, cy - q * .5), (cx - q * .3, cy + q * .5), (cx + q * .8, cy + q * .57)], fill="#33463f", width=4); lines(B, x + 180, yy + 14, 104, 10, "#5c7068", 9, 1.6, j)
        [text(B, x + 180, yy + 0, u, 11, "#2c3f38") for u in [("제1·제2전시실", "제3·제4전시실 · 로비", "기획전시실 · 강당")[j]]]
    for k, t, en, kinds in (("inha", "하와이와 대한민국, 그리고 인천", "Hawaii, Korea and Incheon", ("group", "school")), ("inha2", "한인 디아스포라의 귀환, 인하대 건립", "Inha University, Symbol of Return", ("city", "school")), ("memo", "인천의 이민기념사업", "Commemorating the Emigration", ("group", "city"))): board(B, k, 420, 150, t, en, [(.5, .1, .22, .8, kinds[0]), (.74, .1, .23, .8, kinds[1])], "#a9bfc9", None, "#22343d", "#3f545e", seed=len(t), nl=6, pal=COOL)
    for i, (k, t, c) in enumerate((("now1", "우리나라로 들어온 이주자", "#eceae4"), ("now2", "대한민국 이민 현황", "#1f3552"), ("now3", "문학 속 한인 디아스포라", "#eceae4"))):
        x, y, w, h = B.at(k, 170, 300); rect(B, x, y, w, h, c); dk = c == "#1f3552"; text(B, x + 12, y + 14, t, 17, "#ffffff" if dk else "#2b3a4c", "Serif", maxw=146); lines(B, x + 12, y + 50, 146, 7, "#7f93ab" if dk else "#8c96a2", 8, 2, i)
        if dk: [rect(B, x + 18, y + 120 + 58 * q, 134, 48, "#5c93d8") for q in range(3)]; [pic(B, x + 22, y + 124 + 58 * q, 126, 40, k_, q, COOL) for q, k_ in enumerate(("city", "group", "street"))]
        else: [rect(B, x + 18 + q * 20, y + 230 - v, 13, v, "#c8584a" if q % 2 else "#5b87b8") for q, v in enumerate((22, 34, 48, 60, 82, 74, 96))]; pic(B, x + 12, y + 242, 146, 48, "city", i, COOL)
    x, y, w, h = B.at("blossom", 420, 260); p = Pic(B, x, y, w, h, ("#dfe9f0", "#b7cbd8", "#7d97a8", "#4b6172", "#2b3a47"), 4); p.sky(0, 1, .5); p.hill(.42, .06, 2, 3); p.rect(0, .44, 1, .7, "#8fb0c4"); p.hill(.76, .1, 3, 2); p.r.seed(8)
    for bx in (.12, .3, .82, .95): p.line([(bx, 1), (bx + .02, .5), (bx + .1 * (.5 - bx), .12)], 4, 5); [p.oval(bx + p.r.gauss(.02, .09), p.r.gauss(.3, .14), .012, .018, p.r.choice(("#fbf3f4", "#f3d6de", "#ffffff"))) for _ in range(330)]
    p.done()
    A.save(); B.save(); json.dump({**A.uv, **B.uv}, open(os.path.join(HERE, "data", "emigration_art.json"), "w"), ensure_ascii=False, indent=0); print(len(A.uv), len(B.uv), A.y + A.row, B.y + B.row, [os.path.getsize(os.path.join(OUT, f"mural-{n}.webp")) // 1024 for n in ("em1", "em2")], "KB")
if __name__ == "__main__": build()
