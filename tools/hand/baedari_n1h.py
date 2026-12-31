"""북광장 길 건너(화도진로43번길) 가게 줄. s: 남서쪽 모서리에서 잰 거리(m). 앞면 자리와 높이는 거리사진 두 곳(2025년 8월)에서 잰 값이에요.
s 1.6~29.7 의 3층 네 채는 사진대로, 그 북동쪽 낮은 집들과 분홍 4층은 자리·높이·지붕 빛깔만 사진대로예요(1층은 나무와 차에 가려 단순하게). 읽히지 않는 간판은 비웠어요."""
from cnkit import *
from paeru_jayu1 import fence_
from baedari_book import Pg
from baedari_s2h import up
import baedari_n1_geo as G9
from baedari_n1_geo import row
HS = [(1.6, 9.0, 9.7, "#6fb7d8", "blue"), (9.0, 16.0, 8.6, "#a9d8d0", "mint"), (16.0, 21.5, 9.4, "#2f3236", "black"), (21.5, 29.7, 9.3, "#9fd3e2", "sky"), (29.7, 35.2, 5.0, "#d9d4c8", "low1"), (35.2, 41.3, 5.6, "#c9beb0", "low2"), (41.3, 47.6, 5.0, "#e3e0d8", "low3"), (47.6, 62.8, 13.0, "#d9a0a8", "pink"), (62.8, 71.0, 7.6, "#c8d3da", "e1"), (71.0, 80.0, 7.0, "#cfc8b8", "e2"), (80.0, 89.4, 8.4, "#b9cdb8", "e3")]
ROOF = dict(low1="#9c9a92", low2="#b5483a", low3="#a9adaa", e1="#4f86b5", e2="#5f7f66", e3="#5fa07f")
def houses(h):
    for a, b, H, c, k in HS:
        d = 8.0 if a > 47 else 7.9; p = Pg([row(a + .03, 0), row(b - .03, 0), row(b - .03, -d), row(a + .03, -d)]); fr = (np.array(row(a)) + np.array(row(b))) / 2; mat = "stucco"
        (q, *r), gy = up(h, p, H, (c, mat), [tuple(fr)], side=(c, mat), par=.35, roof=ROOF.get(k, "#a3a19a"), capcol="#c9c6bd", y=h.gy(*row((a + b) / 2, .8)) + .03); L = q.L; one(h, q, L, k, c, H); fence_(h, np.array(row(a, 0)), np.array(row(b, 0)), gy - .5, gy + 3.4)
def one(h, q, L, k, c, H):
    gw = "#4a5a64"; W3 = lambda xs, y0, y1, w, fc="#eef0ef": [q.w(x - w / 2, x + w / 2, y0, y1, n=2, fc=fc, gl=gw) for x in xs]; fl = 3.15
    base = lambda n, bk="#3a3f40", y=2.55: [q.gl(.3 + (L - .6) * i / n, .3 + (L - .6) * (i + 1) / n - .12, .15, y, back=bk, sash="silver", n=2) for i in range(n)]
    if k == "blue":
        W3([L * .22, L * .52], 4.4, 5.7, 1.25); W3([L * .22, L * .52], 7.3, 8.5, 1.25); [q.b(L * .82 - .22, L * .82 + .22, y - .22, y + .22, .0, .03, "#1f2a33", skip="b") for y in (5.0, 6.6, 8.2)]; q.b(0, L, 9.5, 9.7, .0, .3, "#8a7a66", skip=""); base(3); q.b(.1, L - .1, 2.62, 3.35, .0, .16, "#e9ecec", skip="b"); q.aw(.2, L * .5, 2.3, 2.62, .9, "#3f7ca6")
    elif k == "mint":
        W3([L * .2, L * .55, L * .86], 4.2, 5.4, 1.15); W3([L * .2, L * .55, L * .86], 6.6, 7.8, 1.15); base(3); q.b(.1, L - .1, 2.62, 3.3, .0, .15, "#dfe6e2", skip="b"); q.b(0, L, 8.45, 8.6, .0, .12, "#7fb5ab", skip="")
    elif k == "black":
        W3([L * .27, L * .74], 4.4, 5.6, 1.35); W3([L * .27, L * .74], 6.9, 8.0, 1.35); q.b(.0, L, 8.35, 9.35, .0, .10, "#3a3d42", skip="b"); [q.b(x, x + .55, 8.62, 9.08, .10, .13, "#cfd3d4", skip="b") for x in np.arange(1.0, L - 1.2, .82)]; base(2, "#22262a"); q.b(.0, L, 2.6, 3.4, .0, .15, "#1d1f22", skip="b"); q.aw(.3, L - .3, 2.3, 2.6, .8, "#2b2e31")
    elif k == "sky":
        W3([L * .18, L * .5, L * .82], 4.3, 5.5, 1.2); W3([L * .18, L * .5, L * .82], 7.0, 8.2, 1.2); q.b(0, L, 6.1, 6.3, .0, .06, "#7fbccd", skip="b"); q.b(0, L, 9.1, 9.3, .0, .12, "#7fbccd", skip=""); base(4); q.b(.1, L * .48, 2.6, 3.3, .0, .16, "#e6ddc6", skip="b"); q.b(L * .52, L - .1, 2.6, 3.3, .0, .16, "#3f8f73", skip="b"); q.aw(L * .52, L - .2, 2.25, 2.6, 1.0, "#3f8f73")
    elif k == "low1": base(3); q.b(.1, L - .1, 2.6, 3.5, .0, .2, "#b8322c", skip="b"); W3([L * .3, L * .7], 3.8, 4.6, 1.0); q.aw(.2, L - .2, 2.2, 2.55, 1.1, "#3f8f5f")
    elif k == "low2": base(3); q.b(.1, L * .55, 2.6, 3.4, .0, .2, "#e9e4d6", skip="b"); q.b(L * .6, L - .1, 2.6, 3.4, .0, .2, "#b8322c", skip="b"); W3([L * .25, L * .7], 3.9, 5.0, 1.2); q.aw(.2, L - .2, 2.2, 2.55, 1.1, "#c8b89a")
    elif k == "low3": base(3); q.b(.1, L - .1, 2.6, 3.4, .0, .2, "#3f6fa0", skip="b"); W3([L * .5], 3.7, 4.5, 2.2)
    elif k == "pink": base(6); q.b(.1, L - .1, 2.7, 3.5, .0, .18, "#efe6e2", skip="b"); [W3(np.linspace(L * .08, L * .92, 7), y, y + 1.3, 1.25) for y in (4.6, 7.6, 10.6)]
    else: base(3); q.b(.1, L - .1, 2.65, 3.4, .0, .18, {"e1": "#e9ecec", "e2": "#c86a3a", "e3": "#e3dcc8"}[k], skip="b"); W3(np.linspace(L * .2, L * .8, 3), 4.4, 5.6, 1.2)
    for s, y in ((L * .1, 3.7), (L * .92, 6.4)):
        if y < H - 1 and k in ("blue", "mint", "sky", "black", "pink"): q.acu(s, y)
