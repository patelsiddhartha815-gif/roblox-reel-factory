@echo off
rem setd.cmd <reel> <set,set>: rebuild sets only (no render)
cd /d {ROOT}\ae-mcp\block-reels\%1
python -c "import sys;sys.path[:0]=['.','{ROOT}/tools'];import fullspeed;fullspeed.on();import run;run.scene(False,sys.argv[1].split(','))" %2 > work\setd.log 2>&1
echo SETD END >> work\setd.log
