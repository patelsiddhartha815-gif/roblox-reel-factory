cd /d {ROOT}\ae-mcp\block-reels
python pre.py dream > dream\work\pre.log 2>&1
python st.py dream > dream\work\st.log 2>&1
python pre.py fear 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 > fear\work\pre.log 2>&1
python st.py fear > fear\work\st.log 2>&1
python pre.py cloud > cloud\work\pre.log 2>&1
python st.py cloud > cloud\work\st.log 2>&1
