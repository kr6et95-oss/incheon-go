"""내 아바타(작은 몸)의 손: 손가락 다섯이 갈라진 편 손과 쥔 손. 결과 → ../../avatar-hands.js (avatar.js 가 불러요)
좌표: 팔꿈치 아래 마디 기준. 팔은 -y 로 뻗고, 손등이 +z, 엄지는 몸 쪽. 여기서는 오른손(sx=-1, 엄지 +x)을 만들고 왼손은 뒤집어 써요"""
import base64,sys
from hand import *
OPEN=dict(i=(-9,[8,14,9]),m=(-2,[10,17,10]),r=(5,[13,20,12]),p=(13,[14,22,12]),t=[(-.021,-.008,-.022),(-.047,-.016,-.050),(-.057,-.022,-.076),(-.060,-.026,-.100)])
FIST=dict(i=(2,[70,84,50]),m=(0,[72,86,52]),r=(-1,[74,86,52]),p=(-3,[74,84,50]),t=[(-.021,-.012,-.022),(-.038,-.034,-.042),(-.024,-.056,-.062),(.004,-.062,-.072)])
def soft(H,p):   # 힘줄·마디가 도드라지지 않는 통통한 손
    d=box(p,(-.001,-.002,-.045),(.0375,.0135,.040),.0130); d=smin(d,ell(p,(-.022,-.010,-.040),(.021,.014,.032)),.014); out=None
    for k in 'imrp':
        q,D=H.F[k]; R=RAD[k]; r=[R[0]*1.10,R[1]*1.12,R[2]*1.12,R[2]*1.06]; e=cone(p,q[0],q[1],r[0],r[1]); e=smin(e,cone(p,q[1],q[2],r[1],r[2]),.004); e=smin(e,cone(p,q[2],q[3]-D[2]*r[3],r[2],r[3]),.004); e=smin(d,e,.010); out=e if out is None else smin(out,e,.0012)
    a,b,c,e=H.t; g=smin(cone(p,a,b,.0150,.0118),cone(p,b,c,.0116,.0108),.006); g=smin(g,cone(p,c,e-n(e-c)*.009,.0110,.0102),.005); return smin(out,smin(d,g,.016),.0016)
def make(pose,S,fat,off,target,h):
    H=Hand(pose); SX,SY,SZ=S; m=min(S)
    def f(p):   # 아바타 자리 → 손 자리
        q=np.stack([p[...,0]/SX,(p[...,2]-off[1])/SY,(p[...,1]-off[0])/SZ],-1)*V(-1,1,1); d=soft(H,q)*m-fat
        w=cone(p,V(0,off[0]+.030,off[1]),V(0,off[0]-.004,off[1]*.8),.0240,.0230)*.9; return smin(d,w,.012)
    lo,hi=V(-.072,-.245,-.070),V(.072,-.092,.052); cut=lambda p: smax(f(p),p[...,1]+.104,.003); v,t,N=mesh(cut,lo,hi,h,target); return v,t,N
out=[]
for nm,pose,S,fat,off in(("open",OPEN,(.84,.92,.60),.0012,(-.108,.002)),("fist",FIST,(.88,.84,.70),.0010,(-.108,.016))):
    for lv,tg,h in(("",1300,.0022),("Lo",330,.0032)):
        v,t,N=make(pose,S,fat,off,tg,h); q=np.round(v*150000).astype(np.int16); n8=np.round(np.clip(N,-1,1)*127).astype(np.int8); assert len(v)<65536; print(nm+lv,len(v),len(t),v.min(0).round(3),v.max(0).round(3)); b=lambda a: base64.b64encode(a.tobytes()).decode(); out.append(f'  {nm}{lv}: ["{b(q)}", "{b(n8)}", "{b(t.astype(np.uint16))}"],')
open('../../avatar-hands.js','w').write("""// INCHEON GO! — 내 아바타의 손(손가락 다섯이 갈라진 모양). tools/people/mkchibi.py 가 만들어요: [자리(0.005 mm 단위), 법선, 세모꼴]
const D = {
"""+"\n".join(out)+"""
};
const raw = (s, T) => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return new T(u.buffer); };
/** kind: "open" | "fist", lo: 멀리 있는 사람, flip: 왼손(뒤집기) */
export function handData(kind, lo = false, flip = false) {
  const [p, n, t] = D[kind + (lo ? "Lo" : "")], P = Float32Array.from(raw(p, Int16Array), (v) => v / 150000), N = Float32Array.from(raw(n, Int8Array), (v) => v / 127), I = raw(t, Uint16Array);
  if (flip) { for (let i = 0; i < P.length; i += 3) { P[i] = -P[i]; N[i] = -N[i]; } for (let i = 0; i < I.length; i += 3) { const a = I[i + 1]; I[i + 1] = I[i + 2]; I[i + 2] = a; } } return { P, N, I };
}
""")
