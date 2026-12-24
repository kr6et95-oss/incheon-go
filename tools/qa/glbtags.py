# 바뀐 GLB 의 ?v= 를 data/*.js 에서 올려요: python3 glbtags.py 20261224r
import re,subprocess,sys,glob
R='/home/claude/incheon-go'; tag=sys.argv[1]
st=subprocess.run(['git','status','--porcelain','assets'],cwd=R,capture_output=True,text=True).stdout.splitlines()
ch=[l[3:] for l in st if l[3:].endswith('.glb')]
for f in glob.glob(R+'/data/*.js')+[R+'/walk-3d.js']:
    s=open(f).read(); o=s
    for g in ch: s=re.sub(re.escape('./'+g)+r'\?v=[0-9a-z-]+','./'+g+'?v='+tag,s)
    if s!=o: open(f,'w').write(s); print(f,sum(s.count('./'+g+'?v='+tag) for g in ch))
print(len(ch),ch)
