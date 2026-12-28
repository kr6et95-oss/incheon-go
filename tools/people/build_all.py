# 2026-12-28부터 게임은 people.bin 을 쓰지 않아요(사람은 avatar.js, 내 손만 data/hand.bin = "a:card" 조각).
import struct,json,time,sys
from concurrent.futures import ProcessPoolExecutor
from figs import *; from head import Head,HEADS
# 2026-12-28부터 게임은 people.bin 을 쓰지 않아요(사람은 avatar.js, 내 손만 data/hand.bin = "a:card" 조각).
import mkhand
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def skin(P,m):   # 뼈: 0 몸, 1·2 팔(-x) 위·아래, 3·4 팔(+x), 5·6·7 다리(-x) 넓적다리·정강이·발, 8·9·10 다리(+x)
    v,c=m['v'],m['c']; A=np.zeros(len(v),int); B=np.zeros(len(v),int); w=np.zeros(len(v)); y=v[:,1]; right=v[:,0]>0
    for sx,b0 in((-1,1),(1,3)):
        S,E,W=P.S[sx],P.E[sx],P.W[sx]; ds=P.sleeve(v,sx); dt=P.torso(v); side=(v[:,0]*sx>.05); hand=(c==SKIN)|(c==NAIL)
        arm=np.where(hand,1.0,smooth(-.025,.030,dt-ds))*side*(np.isin(c,[TOP,SKIN,NAIL,ACC,WHITE])); arm=np.where((c==SKIN)&(y>1.42),0,arm); t=along(v,E,W); fo=smooth(-.045,.045,t)
        up=arm>0; far=(fo>0)&(arm>.98); A=np.where(up,np.where(far,b0,0),A); B=np.where(up,np.where(far,b0+1,b0),B); w=np.where(up,np.where(far,fo,arm),w)
    leg=np.isin(c,[PANTS]); 
    for sx,b0 in((-1,5),(1,8)):
        s=(v[:,0]*sx>=0); l=leg&s; th=smooth(.95,.80,y); kn=smooth(.545,.425,y); lo=kn>0; A=np.where(l,np.where(lo,b0,0),A); B=np.where(l,np.where(lo,b0+1,b0),B); w=np.where(l,np.where(lo,kn,th),w)
        f=np.isin(c,[SHOE,SOLE])&s&(y<.3); A=np.where(f,b0+2,A); B=np.where(f,b0+2,B); w=np.where(f,0,w)
        if P.O['hem']<-.1: k=(c==TOP)&(y<.88)&s&(w<.02); A=np.where(k,0,A); B=np.where(k,b0,B); w=np.where(k,.62*smooth(.88,.48,y),w)
    J=[[0,.90,0]]+sum([[P.S[sx].tolist(),P.E[sx].tolist()] for sx in(-1,1)],[])+sum([[P.H[sx].tolist(),P.K[sx].tolist(),P.A[sx].tolist()] for sx in(-1,1)],[]); return A,B,w,J
def job(a):
    kind,k,hi=a
    if kind=='head': m=Head(HEADS[k]).build(hi); meta={}
    elif kind=='arm':
        mkhand.H=.0016; m=mkhand.fp(); meta=m.pop('meta')
    else:
        P=Person({**FIG,**WALK}[k]); m=P.build(hi).bake(); meta=dict(neck=[round(float(x),4) for x in P.neck],lean=round(float(np.arctan2(P.TR[2,1],P.TR[1,1])),3)); m['b']=np.where((m['c']==SKIN),.35,0); gs=[a['g'] for a in {**FIG,**WALK}[k]['arms'] if 'g' in a]
        if gs: meta['g']=gs[0]
        if kind=='walk': A,B,w,J=skin(P,m); m['bone']=np.stack([A,B,np.round(w*255)],-1).astype(np.uint8); meta['J']=[[round(float(x),4) for x in j] for j in J]
    return kind,k,hi,m,meta
if __name__=='__main__':
    t0=time.time(); jobs=[('body',k,h) for k in FIG for h in(True,False)]+[('head',k,h) for k in HEADS for h in(True,False)]+[('walk',k,True) for k in WALK]+[('arm','card',True)]
    with ProcessPoolExecutor(2) as ex: R=list(ex.map(job,jobs))
    head=[];buf=bytearray()
    def put(b):
        while len(buf)%4: buf.append(0)
        o=len(buf); buf.extend(b); return o
    for kind,k,hi,m,meta in R:
        v=m['v']; lo,hi_=v.min(0),v.max(0); s=np.maximum(hi_-lo,1e-6)/65535; q=np.round((v-lo)/s).astype(np.uint16); nn=np.round(np.clip(m['n'],-1,1)*127).astype(np.int8); assert len(v)<65536 and np.isfinite(v).all() and np.isfinite(m['n']).all(),k
        e=dict(k=('w:' if kind=='walk' else 'h:' if kind=='head' else 'a:' if kind=='arm' else 'b:')+k+('' if hi else '.lo'),n=len(v),t=len(m['t']),lo=[round(float(x),6) for x in lo],s=[float('%.6g'%x) for x in s],p=put(q.tobytes()),o=put(nn.tobytes()),c=put(m['c'].astype(np.uint8).tobytes()),a=put(np.round(np.clip(m['a'],0,1)*255).astype(np.uint8).tobytes()),b=put(np.round(np.clip(m.get('b',np.zeros(len(v))),0,1)*255).astype(np.uint8).tobytes()),i=put(m['t'].astype(np.uint16).tobytes()),m=meta)
        if 'bone' in m: e['w']=put(m['bone'].tobytes())
        head.append(e)
    H=json.dumps(head,separators=(',',':')).encode(); H+=b' '*((4-len(H)%4)%4); open('../../data/people.bin','wb').write(struct.pack('<II',0x4c505049,len(H))+H+bytes(buf)); print(len(H)+len(buf),'bytes',round(time.time()-t0,1),'s'); print({e['k']:e['t'] for e in head})
