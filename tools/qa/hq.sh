#!/bin/bash
# hq.sh 장소:간격 … : 구멍 찾기 → 그림까지 차례로 (로그 /tmp/hall.log)
for q in "$@"; do s=${q%%:*}; cd /home/claude/lm; PORT=8675 timeout 1800 node holes.mjs $s ${q##*:} > /tmp/holes-$s.log 2>&1; bash hv.sh $s 20; echo "$s $(date +%H:%M:%S) $(head -1 /tmp/hvs/$s.txt)" >> /tmp/hall.log; done; echo HDONE >> /tmp/hall.log
