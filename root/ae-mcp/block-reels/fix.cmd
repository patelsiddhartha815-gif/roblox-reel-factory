cd /d {ROOT}\ae-mcp\block-reels\%1
python -c "import sys;sys.path[:0]=['.','{ROOT}/tools'];import fullspeed;fullspeed.on();import run;run.scene(False,sys.argv[1].split(','))" %2 > work\fix.log 2>&1
python {ROOT}\ae-mcp\block-reels\rn.py > work\render.log 2>&1
echo RENDER END >> work\render.log
