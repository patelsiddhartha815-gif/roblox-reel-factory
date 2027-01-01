cd {ROOT}/ae-mcp/block-reels/dadi2
S={ROOT}/ae-mcp/story-reels-dec
ffmpeg -v error -y -i out/film.mp4 -an -c:v copy $S/renders/dg_v.mp4 && cd $S && python -X utf8 mix_dg.py
ls -la renders/dg_*.mp4
