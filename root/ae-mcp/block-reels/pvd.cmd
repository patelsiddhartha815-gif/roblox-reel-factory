@echo off
rem pvd.cmd <reel> [shots]: preview detached (Git bash, not WSL)
cd /d {ROOT}\ae-mcp\block-reels
"C:\Program Files\Git\bin\bash.exe" pv2.sh %* > %1\work\pv.txt 2>&1
