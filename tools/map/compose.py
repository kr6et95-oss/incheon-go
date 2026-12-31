"""길지도 그림 다듬기: 위에서 찍은 그림(topmap.mjs) + 걸어 닿는 자리 → assets/walk/maps/<장면>.webp 와 data/walk-maps.json
걸을 수 있는 길·마당은 또렷하게, 아직 못 가는 곳은 옅게 눌러서 어디로 걸어갈 수 있는지 한눈에 보이게 해요.
  python3 -B tools/map/compose.py <장면> /tmp/tm/<장면>.png x0,z0,x1,z1 태그 [같은 그림을 쓰는 다른 장면 …]
"""
import sys, os, json, numpy as np
from PIL import Image, ImageFilter
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
s, png, bx, tag, *more = sys.argv[1:]; x0, z0, x1, z1 = map(float, bx.split(",")); I = Image.open(png).convert("RGB"); R = Image.open(png.replace(".png", ".reach.png")).convert("L"); W, H = I.size; k = W / (x1 - x0)
r = max(1, round(1.2 * k)) * 2 + 1; m = R.filter(ImageFilter.MaxFilter(r)).filter(ImageFilter.MinFilter(r)); m = m.filter(ImageFilter.GaussianBlur(.5 * k + .4)); a = np.asarray(m, np.float32)[..., None] / 255                      # 난간·화분에 잘게 끊긴 자리는 이어 붙여요
A = np.asarray(I, np.float32) / 255; g = A @ np.array([.3, .59, .11], np.float32); far = (A * .45 + g[..., None] * .55) * .60 + np.array([.86, .88, .84], np.float32) * .30                                     # 못 가는 곳: 빛깔을 빼고 살짝 흐리게
near = np.clip((A - .5) * 1.06 + .545, 0, 1); near = near + (1 - near) * np.array([.17, .155, .10], np.float32); out = far * (1 - a) + near * a
e = np.asarray(m.filter(ImageFilter.MaxFilter(3)), np.float32) - np.asarray(m.filter(ImageFilter.MinFilter(3)), np.float32); e = np.clip(e / 255 * 1.1, 0, 1)[..., None] * .55; out = out * (1 - e) + np.array([1., .97, .84], np.float32) * e                      # 가장자리는 가는 밝은 줄
O = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.1, 60, 2)); p = os.path.join(ROOT, "assets", "walk", "maps", (more[0][1:] if more and more[0][0] == "@" else s) + ".webp"); O.save(p, quality=80, method=6)
LB = json.load(open(os.path.join(ROOT, "tools", "map", "labels.json"))); J = os.path.join(ROOT, "data", "walk-maps.json"); d = json.load(open(J))
for q in [s] + [m_ for m_ in more if m_[0] != "@"]: d[q] = {**d.get(q, {}), "img": f"./assets/walk/maps/{os.path.basename(p)}?v={tag}", "box": [round(v) for v in (x0, z0, x1, z1)], "w": W, "h": H, "labels": [l for l in (LB.get(q) or LB.get(s) or d.get(q, {}).get("labels", [])) if x0 + 4 < l[0] < x1 - 4 and z0 + 4 < l[1] < z1 - 4]}
json.dump(d, open(J, "w"), ensure_ascii=False, separators=(",", ":")); print(s, (W, H), os.path.getsize(p) // 1024, "KB")
