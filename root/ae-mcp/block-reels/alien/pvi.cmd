cd /d {ROOT}\ae-mcp\block-reels
python pre.py alien %* > alien\work\pre.log 2>&1
python st.py alien > alien\work\st.log 2>&1
echo STDONE >> alien\work\st.log
