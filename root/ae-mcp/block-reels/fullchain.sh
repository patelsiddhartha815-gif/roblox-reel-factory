#!/bin/bash
# fullchain.sh <reel being built | -> <reel>.. : wait for its FULL END, then full scene + real-timing stills of all, one after the other
cd {ROOT}/ae-mcp/block-reels; w=$1; shift
[ "$w" != "-" ] && until grep -q "FULL END" $w/work/full.log 2>/dev/null; do sleep 3; done
for r in "$@"; do [ "$r" != "$w" ] && { (cd $r && python tm.py); cmd //c "{ROOT}\\ae-mcp\\block-reels\\full.cmd $r"; }; done
for r in "$@"; do bash allst.sh $r > $r/work/allst.log 2>&1; echo "ALLST END" >> $r/work/allst.log; done
