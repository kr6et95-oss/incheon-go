#!/bin/bash
# hv.sh 장소 [개수] : holes 뭉치를 눈으로 → /tmp/hvs/<장소>.jpg , 목록 /tmp/hvs/<장소>.txt
cd /home/claude/lm; N=${2:-20}; mkdir -p /tmp/hvs; rm -f /tmp/hvs/$1.jpg; python3 hc.py $1 $N > /tmp/hvs/$1.txt; cp /tmp/hv.txt /tmp/hvs/$1.pts; rm -f /tmp/hvs/$1-*.jpg; STEP=${STEP:-1300} PORT=${PORT:-8674} timeout 900 node view.mjs $1 /tmp/hvs/$1 "$(cat /tmp/hvs/$1.pts)" > /tmp/hvs/$1.log 2>&1
python3 - $N $1 <<'P'
import sys,os
from PIL import Image, ImageDraw
n=int(sys.argv[1]); s=sys.argv[2]; n=len([i for i in range(n) if os.path.exists(f'/tmp/hvs/{s}-{i}.jpg')]); R=(n+3)//4; im=Image.new('RGB',(4*480,max(1,R)*270))
for i in range(n):
    a=Image.open(f'/tmp/hvs/{s}-{i}.jpg').convert('RGB').resize((480,270)); d=ImageDraw.Draw(a); d.rectangle((0,0,40,20),fill=(0,0,0)); d.text((5,4),str(i),fill=(255,255,0)); im.paste(a,((i%4)*480,(i//4)*270))
im.save(f'/tmp/hvs/{s}.jpg',quality=88)
P
