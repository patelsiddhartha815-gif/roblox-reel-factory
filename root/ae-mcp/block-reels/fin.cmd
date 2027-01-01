cd /d {ROOT}\ae-mcp\block-reels\%1
echo start > work\render.log
python -c "import sys;sys.path[:0]=[chr(46)];import run;run.py(chr(102)+chr(105)+chr(110)+chr(105)+chr(115)+chr(104)+chr(46)+chr(112)+chr(121))" >> work\render.log 2>&1
echo RENDER END >> work\render.log
