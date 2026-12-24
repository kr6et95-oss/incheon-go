import sys,os
from PIL import Image,ImageDraw,ImageFont
out,*L=sys.argv[1:]; W,H=640,400; im=Image.new("RGB",(W*3,H*((len(L)+2)//3)),"#111"); d=ImageDraw.Draw(im); f=ImageFont.load_default(26)
for i,q in enumerate(L):
    p,t=q.split("|"); a=Image.open(p).convert("RGB").resize((W,H)); im.paste(a,((i%3)*W,(i//3)*H)); os.remove(p)
    if i%3==0: d.rectangle(((0,(i//3)*H),(250,(i//3)*H+34)),fill="#000"); d.text((6,(i//3)*H+3),"("+t+")",font=f,fill="#ffe14a")
im.save(out,quality=84)
