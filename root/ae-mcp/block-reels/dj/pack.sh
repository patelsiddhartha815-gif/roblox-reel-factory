cd {ROOT}/ae-mcp/block-reels/dj
S={ROOT}/ae-mcp/story-reels-dec
ffmpeg -v error -y -i out/film.mp4 -an -c:v copy $S/renders/dj_v.mp4 && cd $S && python -X utf8 mix_dj.py
ls -la renders/dj_*.mp4
