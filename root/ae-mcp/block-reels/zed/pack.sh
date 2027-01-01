cd {ROOT}/ae-mcp/block-reels/zed
S={ROOT}/ae-mcp/story-reels-dec
ffmpeg -v error -y -i out/film.mp4 -an -c:v copy $S/renders/zd_v.mp4 && cd $S && python -X utf8 mix_zd.py
ls -la renders/zd_*.mp4
