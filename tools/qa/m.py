import sys
from PIL import Image
out,cols,w,h,*L=sys.argv[1:]; cols,w,h=int(cols),int(w),int(h)
im=Image.new('RGB',(cols*w,-(-len(L)//cols)*h))
for i,n in enumerate(L):
    try: a=Image.open(n).convert('RGB').resize((w,h)); im.paste(a,((i%cols)*w,(i//cols)*h))
    except Exception as e: print(n,e)
im.save(out,quality=88)
