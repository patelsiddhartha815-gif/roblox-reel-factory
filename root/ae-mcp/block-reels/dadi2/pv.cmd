cd /d {ROOT}\ae-mcp\block-reels
python pre.py dadi2 %* > dadi2\work\pre.log 2>&1
python st.py dadi2 > dadi2\work\st.log 2>&1
echo STDONE >> dadi2\work\st.log
