# bash allst.sh <reel> [shots]: after full.cmd: two frames of each shot at the REAL timing on the Intel chip -> work/prev.jpg
d=$1; shift; F=$(cd $d; python -c "
import sys;sys.path.insert(0,'.');import run
S=sys.argv[1:]
print(*[f for c in run.cuts() if not S or str(c['i']) in S for f in (c['a']+max(2,int((c['b']-c['a'])*.12)),c['a']+int((c['b']-c['a'])*.85))])" "$@")
echo $F > $d/work/pre.txt; python st.py $d $F > $d/work/st.log 2>&1; python sh.py $d; echo ALLST END $d
