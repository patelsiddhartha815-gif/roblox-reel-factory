@echo off
cd /d {ROOT}\ae-mcp\block-reels\%1
python lib\finish.py < nul > work\fin.log 2>&1
echo RENDER END >> work\render.log
"C:\Program Files\Git\bin\bash.exe" {ROOT}/ae-mcp/block-reels/post3.sh %1 %2 %3 < nul > work\post3.log 2>&1
