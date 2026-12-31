"""바뀐 파일의 판 번호(?v=)를 올려요: python3 -B tools/bump.py 20270101-w448 [더 올릴 파일 …]
git 에서 바뀐 것으로 나온 .js·.css·.glb·.json·.webp 를 찾아, 그것을 부르는 자리(js·html·json)의 ?v= 를 새 번호로. 부르는 js 도 바뀌므로 끝까지 되풀이해요."""
import re, subprocess, sys, os, glob
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); tag = sys.argv[1]; todo = [l[3:].strip('"') for l in subprocess.run(["git", "status", "--porcelain", "-uall"], capture_output=True, text=True).stdout.splitlines() if not l.startswith((" D", "D "))] + sys.argv[2:]
todo = [f for f in todo if re.search(r"\.(js|css|glb|json|webp|png|jpg|mp3|ktx2)$", f) and not f.startswith(("tools/", "node_modules/"))]; done = set(); src = [f for f in glob.glob("*.js") + ["index.html"] + glob.glob("data/*.js") + glob.glob("data/*.json") if os.path.exists(f)]
while todo:
    f = todo.pop(); b = os.path.basename(f)
    if f in done: continue
    done.add(f)
    for s in src:
        t = open(s, encoding="utf8").read(); n = re.sub(r"(?<![\w-])(" + re.escape(b) + r")\?v=[\w.-]+", lambda m: f"{m[1]}?v={tag}", t)
        if n != t: open(s, "w", encoding="utf8").write(n); print(b, "→", s); s not in done and s != "index.html" and todo.append(s)
