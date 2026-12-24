#!/bin/bash
# mt.sh <scene> : 동네 GLB 를 만들어 assets/walk 에 놓기 (로그 /tmp/<scene>.log)
cd /home/claude/incheon-go/tools; ulimit -v 6000000; python3 -u -B make_town.py $1 /tmp/$1-town.glb > /tmp/$1.log 2>&1 && cp /tmp/$1-town.glb ../assets/walk/$1-town.glb && echo BUILT >> /tmp/$1.log || echo FAILED >> /tmp/$1.log
