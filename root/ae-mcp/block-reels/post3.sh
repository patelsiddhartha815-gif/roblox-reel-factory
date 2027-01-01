# bash post3.sh <reel> <id> <master name>: waits for RENDER END, mixes the sound, copies the master, checks it
cd {ROOT}/ae-mcp/block-reels; d=$1; i=$2; M={ROOT}/story-reels-dec/$3.mp4
until grep -q "RENDER END" $d/work/render.log 2>/dev/null; do sleep 4; done
tail -n 3 $d/work/render.log; bash $d/pack.sh 2>&1 | head -4 | cut -c1-300
cp {ROOT}/ae-mcp/story-reels-dec/renders/${i}_m.mp4 $M
(python -X utf8 deliv.py $d $M > $d/work/deliv.txt 2>&1) & 
({ROOT}/apps/voice-local/env/Scripts/python.exe -X utf8 {ROOT}/tools/slowcheck.py $i $M > $d/work/slow.txt 2>&1) &
wait; tail -n 6 $d/work/deliv.txt | cut -c1-500; tail -n 1 $d/work/slow.txt
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration,r_frame_rate -of csv=p=0 $M; ls -la $M
echo POST3 END $d
