@echo off
rem full3.cmd <reel> <reel> <reel>: full scene + stills at the real timing, one reel after another
cd /d {ROOT}\ae-mcp\block-reels
for %%r in (%*) do (
 cmd /c full.cmd %%r
 "C:\Program Files\Git\bin\bash.exe" allst.sh %%r > %%r\work\all.txt 2>&1
)
