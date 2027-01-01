@echo off
rem pvq.cmd <reel to wait for> <reel> [shots]: preview after another preview has ended
cd /d {ROOT}\ae-mcp\block-reels
:w
findstr /c:"PV2 END" %1\work\pv.txt >nul 2>&1 && goto go
ping -n 3 127.0.0.1 >nul
goto w
:go
"C:\Program Files\Git\bin\bash.exe" pv2.sh %2 %3 %4 %5 %6 %7 %8 %9 > %2\work\pv.txt 2>&1
