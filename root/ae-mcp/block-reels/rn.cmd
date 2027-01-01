cd /d {ROOT}\ae-mcp\block-reels\%1
python {ROOT}\ae-mcp\block-reels\rn.py > work\render.log 2>&1
echo RENDER END >> work\render.log
