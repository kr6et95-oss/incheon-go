"""bump.py <새 표> <바뀐 파일…>: 바뀐 파일을 부르는 쪽의 ?v= 표를 모두 올리고, 그래서 바뀐 파일도 차례로 올려요. transit-*.js 는 transit.js 의 표를 물려받아요."""
import sys,re,os,glob
os.chdir('/home/claude/incheon-go'); tag=sys.argv[1]; ch=set(sys.argv[2:]); files=glob.glob('*.js')+['index.html']+glob.glob('data/*.js')
if any(f.startswith('transit-') for f in ch): ch.add('transit.js')
done=set(); touched=set()
while ch-done:
    f=sorted(ch-done)[0]; done.add(f)
    if f=='index.html': continue
    for g in files:
        s=open(g,encoding='utf-8').read(); t=re.sub(r'((?:\./)?'+re.escape(f)+r')\?v=[A-Za-z0-9-]+',lambda m:m.group(1)+'?v='+tag,s)
        if t!=s:
            open(g,'w',encoding='utf-8').write(t); touched.add(g)
            if g not in ch: ch.add(g)
            if g.startswith('transit-'): ch.add('transit.js')
print('changed',sorted(done)); print('touched',sorted(touched))
