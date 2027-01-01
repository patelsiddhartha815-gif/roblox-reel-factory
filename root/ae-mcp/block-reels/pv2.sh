# bash pv2.sh <reel> shots...: build + pose + stills (Intel) + sheet
d=$1; python pre.py "$@" > $d/work/pre.log 2>&1; python st.py $d > $d/work/st.log 2>&1; python sh.py $d; echo PV2 END $d; tail -n 1 $d/work/pre.log; tail -n 1 $d/work/st.log
