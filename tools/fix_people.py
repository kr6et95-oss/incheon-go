"""모형(glb) 속 배경 사람의 자리를 고쳐요: python3 tools/fix_people.py 고칠목록.json [--write]
목록은 tools/check/people_check.mjs 를 FIX=1 로 돌린 결과({장면: {F: [[x, y, z, 새x, 새y, 새z(, 앉기 0/1)], …]}}). 모형의 꼭짓점은 그대로 두고 scenes[].extras.people 만 바꿔요. (2027-01-02)"""
import glob, gzip, json, math, os, struct, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
fix = [f for s in json.load(open(sys.argv[1])).values() for f in s.get("F", [])]; write = "--write" in sys.argv; left = {json.dumps(f) for f in fix}
for path in sorted(glob.glob("assets/walk/*.glb")):
    raw = b = open(path, "rb").read(); gz = raw[:2] == b"\x1f\x8b"
    if gz: b = gzip.decompress(raw)
    if b[:4] != b"glTF": continue
    n = struct.unpack("<I", b[12:16])[0]
    try: j = json.loads(b[20:20 + n])
    except ValueError: continue
    hit = 0
    for s in j.get("scenes", []):
        E = s.get("extras") or {}; T = E.get("peopleTile") or 24
        for p in E.get("people") or []:
            for f in fix:
                if abs(p[1] - f[0]) < .02 and abs(p[2] - f[1]) < .02 and abs(p[3] - f[2]) < .02:
                    old = f"{math.floor(p[1] / T)}_{math.floor(p[3] / T)}"; p[1], p[2], p[3] = f[3:6]
                    if len(f) > 6: p[0] = f[6]
                    if p[6] == old: p[6] = f"{math.floor(p[1] / T)}_{math.floor(p[3] / T)}"
                    hit += 1; left.discard(json.dumps(f)); break
    if not hit: continue
    t = json.dumps(j, ensure_ascii=False, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4); rest = b[20 + n:]
    print(path, hit, "명")
    o = b[:8] + struct.pack("<I", 20 + len(t) + len(rest)) + struct.pack("<I", len(t)) + b[16:20] + t + rest
    if gz: o = gzip.compress(o, 9, mtime=0)
    if write: open(path, "wb").write(o); print("   ", len(raw), "→", len(o))
print("못 찾음", len(left), sorted(left)[:6])
