@echo off
rem again.cmd <wait_reel> <reel>: after the full scene of the first reel: full scene + stills of the second (go.py <wait_reel> <reel> renders it)
cd /d {ROOT}\ae-mcp\block-reels
:w
findstr /c:"FULL END" %1\work\full.log >nul 2>&1 && goto go
ping -n 4 127.0.0.1 >nul
goto w
:go
cmd /c full.cmd %2
"C:\Program Files\Git\bin\bash.exe" allst.sh %2 > %2\work\all.txt 2>&1
