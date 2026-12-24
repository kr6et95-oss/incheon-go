# spot.sh scene "x,z x,z" -> /tmp/spot-<scene>.jpg (strips)
rm -rf /tmp/spot; cd /home/claude/lm; PTS=$(python3 /tmp/sp.py $1 "$2") OUT=/tmp/spot PORT=${PORT:-8721} timeout ${T:-600} node tour.mjs $1 > /tmp/spot.log 2>&1
python3 - $1 <<'P'
import sys,glob
from PIL import Image
f=sorted(glob.glob('/tmp/spot/s*.jpg')); im=[Image.open(x) for x in f]; h=sum(int(i.size[1]*.75) for i in im); o=Image.new('RGB',(1440,h)); y=0
for i in im: r=i.resize((1440,int(i.size[1]*.75)),Image.LANCZOS); o.paste(r,(0,y)); y+=r.size[1]
o.save(f'/tmp/spot-{sys.argv[1]}.jpg',quality=88); print(o.size)
P
