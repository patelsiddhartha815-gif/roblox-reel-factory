cd /d {ROOT}\ae-mcp\block-reels\%1
python -c "import sys;sys.path.append(chr(68)+chr(58)+chr(47)+chr(68)+chr(69)+chr(76)+chr(76)+chr(47)+chr(116)+chr(111)+chr(111)+chr(108)+chr(115));import fullspeed;fullspeed.on();sys.path.insert(0,chr(46));import run;run.scene()" > work\full.log 2>&1
echo FULL END >> work\full.log
