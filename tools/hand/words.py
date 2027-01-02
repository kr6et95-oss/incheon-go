"""손으로 지은 구역의 벽 글씨(wtext: 글자 모양 그대로 붙인 간판)가 어디에 무엇이라고 쓰여 있는지 적어 둬요 → tools/data/words_<장면>.json [[x, y, z, yaw, 너비, 글]]
가게 속을 업종에 맞게 고를 때(tools/shop_inside.py) 간판 자료(signs)와 함께 봐요. 모형은 쓰지 않고 짓기만 해요: python3 -B tools/hand/words.py dapdong"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handkit, numpy as np, paeru_china6 as C6, build as B
OUT = []; old = C6.wtext
def wtext(m, f, x, y, z, w, hh, txt, col, *a, **k):
    try: p, q = np.array(f.p(x, y, z), float), np.array(f.p(x, y, z + 1), float); OUT.append([round(float(p[0]), 2), round(float(p[1]), 2), round(float(p[2]), 2), round(math.atan2(q[0] - p[0], q[2] - p[2]), 3), round(float(w), 2), txt])
    except Exception as e: print("글씨 자리를 못 읽음", txt, e)
    return old(m, f, x, y, z, w, hh, txt, col, *a, **k)
C6.wtext = wtext
if __name__ == "__main__":
    s = sys.argv[1]; B.all_(s); json.dump(OUT, open(os.path.join(handkit.TOOLS, "data", f"words_{s}.json"), "w"), ensure_ascii=False, separators=(",", ":")); print(s, "글씨", len(OUT))
