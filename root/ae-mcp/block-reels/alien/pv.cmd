cd /d {ROOT}\ae-mcp\block-reels
python pre.py alien %* > alien\work\pre.log 2>&1
cd alien
python -c "import run;run.still(*open('work/pre.txt').read().split())" > work\st.log 2>&1
echo STDONE >> work\st.log
