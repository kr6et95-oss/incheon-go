import sys, json, struct, io, numpy as np
from PIL import Image
p=sys.argv[1]
f=open(p,'rb'); f.read(12); clen,_=struct.unpack('<II',f.read(8)); js=json.loads(f.read(clen)); blen,_=struct.unpack('<II',f.read(8)); b=f.read(blen); f.close()
iv=js['images'][0]['bufferView']; bv=js['bufferViews'][iv]; assert iv==len(js['bufferViews'])-1
im=np.asarray(Image.open(io.BytesIO(b[bv['byteOffset']:bv['byteOffset']+bv['byteLength']])).convert('RGB')).astype(float)
r,g,bl=im[...,0],im[...,1],im[...,2]
blue=np.clip((bl-r-12)/30,0,1)[...,None]            # 하늘빛이 밴 정도
lum=(0.3*r+0.59*g+0.11*bl)[...,None]/255
C=[float(v) for v in (sys.argv[2] if len(sys.argv)>2 else "92,104,92").split(",")]; bronze=np.array(C)*(0.35+0.9*lum)  # 바꿀 색 (기본: 청동빛)
out=im*(1-blue)+bronze*blue
buf=io.BytesIO(); Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save(buf,'JPEG',quality=88,optimize=True); data=buf.getvalue()
nb=b[:bv['byteOffset']]+data+b'\x00'*((-len(data))%4); bv['byteLength']=len(data); js['buffers'][0]['byteLength']=len(nb)
jb=json.dumps(js,separators=(',',':')).encode(); jb+=b' '*((-len(jb))%4)
with open(p,'wb') as f:
    f.write(struct.pack('<4sII',b'glTF',2,12+8+len(jb)+8+len(nb))); f.write(struct.pack('<II',len(jb),0x4E4F534A)); f.write(jb); f.write(struct.pack('<II',len(nb),0x004E4942)); f.write(nb)
print('retinted', blue.mean().round(3))
