#!/bin/bash
# renderchain.sh <reel>:<id>:<master name> .. : render (retry.py) + post3 one reel after the other; a reel waits for its work/go.ok (touch it after looking at the stills)
cd {ROOT}/ae-mcp/block-reels
for a in "$@"; do IFS=: read r i m <<< "$a"; until [ -f $r/work/go.ok ]; do sleep 3; done
 date; echo render $r; python retry.py $r < /dev/null; bash post3.sh $r $i $m > $r/work/post3.log 2>&1; echo done $r; done
echo CHAIN END
