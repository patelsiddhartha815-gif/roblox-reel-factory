cd /d {ROOT}\ae-mcp\block-reels\%1
python -c "import sys;sys.path[:0]=['.','{ROOT}/tools'];import fullspeed;fullspeed.on();import run;run.scene(True,sys.argv[1].split(','))" %2 > work\sc.log 2>&1
echo SC END >> work\sc.log
