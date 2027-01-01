cd /d {ROOT}\ae-mcp\block-reels
python pre.py dadi2 %* > dadi2\work\pre.log 2>&1
cd dadi2 & python -c "import run;run.still(*open(chr(119)+chr(111)+chr(114)+chr(107)+chr(47)+chr(112)+chr(114)+chr(101)+chr(46)+chr(116)+chr(120)+chr(116)).read().split())" > {ROOT}\ae-mcp\block-reels\dadi2\work\st.log 2>&1
echo STDONE >> {ROOT}\ae-mcp\block-reels\dadi2\work\st.log
