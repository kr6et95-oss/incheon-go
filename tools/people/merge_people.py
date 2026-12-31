"""새로 만든 장면의 사람 조각만 지금 모형에 옮겨 담아요: merge_people.py 지금.glb 새.glb 나갈.glb cut.json"""
import sys, json, struct; sys.path[:0]=['/home/claude/incheon-go/tools']; import glbread, numpy as np
old,new,out,cj=sys.argv[1:]; A,ab=glbread.read_glb(old); B,bb=glbread.read_glb(new)
# 1) 떼어 낼 세모 가운데(새 모형의 사람 조각에서)
P,C,g,n,names=glbread.read_triangles(new)[:5]; P=np.asarray(P); m=np.array(['-people-' in (names[i] or '') for i in n]) if len(names) else None; c=P[m].mean(1); json.dump({"cut":[[round(float(v),4) for v in q] for q in c]},open(cj,'w')); print('사람 세모',int(m.sum()))
# 2) 옛 사람 조각은 자리만 비우고(노드 빼기), 새 사람 조각을 더해요
sc=A['scenes'][A.get('scene',0)]; drop={i for i,q in enumerate(A['nodes']) if '-people-' in (q.get('name') or '')}
def strip(L): return [i for i in L if i not in drop]
sc['nodes']=strip(sc['nodes']); [q.__setitem__('children',strip(q['children'])) for q in A['nodes'] if q.get('children')]
ab=bytearray(ab); fb=A['buffers'][1]['byteLength']; am={}; bm={}; mm={}; nma=len(A['materials']); A['materials']+=B.get('materials',[]); k=0
def bv(i):
    global fb
    if i in bm: return bm[i]
    v=json.loads(json.dumps(B['bufferViews'][i])); e=v['extensions']['EXT_meshopt_compression']; o=e.get('byteOffset',0); d=bytes(bb[o:o+e['byteLength']]); ab.extend(b'\0'*((-len(ab))%4)); e['byteOffset']=len(ab); e['buffer']=0; ab.extend(d); fb+=(-fb)%4; v['buffer']=1; v['byteOffset']=fb; fb+=v['byteLength']; A['bufferViews'].append(v); bm[i]=len(A['bufferViews'])-1; return bm[i]
def ac(i):
    if i in am: return am[i]
    a=json.loads(json.dumps(B['accessors'][i])); a['bufferView']=bv(a['bufferView']); A['accessors'].append(a); am[i]=len(A['accessors'])-1; return am[i]
for q in B['nodes']:
    if '-people-' not in (q.get('name') or ''): continue
    q=dict(q); me=json.loads(json.dumps(B['meshes'][q['mesh']]))
    for p in me['primitives']:
        p['attributes']={a:ac(v) for a,v in p['attributes'].items()}
        if 'indices' in p: p['indices']=ac(p['indices'])
        if 'material' in p: p['material']+=nma
    A['meshes'].append(me); q['mesh']=len(A['meshes'])-1; A['nodes'].append(q); sc['nodes'].append(len(A['nodes'])-1); k+=1
A['buffers'][1]['byteLength']=fb
ex=B['scenes'][B.get('scene',0)]['extras']; print('옛 사람',len(sc['extras'].get('people',[])),'→',len(ex['people']),'칸',k); sc['extras']['people']=ex['people']; sc['extras']['peopleTile']=ex.get('peopleTile',sc['extras'].get('peopleTile'))
for key in ('extensionsUsed','extensionsRequired'): A[key]=sorted(set(A.get(key,[]))|set(B.get(key,[])))
if not A['extensionsRequired']: A.pop('extensionsRequired')
A['buffers'][0]['byteLength']=len(ab); j=json.dumps(A,ensure_ascii=False,separators=(',',':')).encode(); j+=b' '*((-len(j))%4); ab+=b'\0'*((-len(ab))%4)
open(out,'wb').write(struct.pack('<4sII',b'glTF',2,12+8+len(j)+8+len(ab))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(ab),b'BIN\0')+ab)
