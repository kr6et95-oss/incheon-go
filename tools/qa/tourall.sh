#!/bin/bash
cd /home/claude/lm
for q in "$@"; do s=${q%%:*}; g=${q##*:}; PORT=8765 timeout 3000 node tour.mjs $s $g > /tmp/tour-$s.log 2>&1; echo "$s $(ls /home/claude/qa/tour/$s/*.jpg 2>/dev/null | wc -l) $(date +%H:%M)" >> /tmp/tourall.log; done
echo ALL >> /tmp/tourall.log
