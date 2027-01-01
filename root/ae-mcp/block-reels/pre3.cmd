@echo off
cd /d {ROOT}\ae-mcp\block-reels
for %%d in (cloud fear dream) do python pre.py %%d > %%d\work\pre.log 2>&1
