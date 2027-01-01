cd {ROOT}/ae-mcp/block-reels/alien
S={ROOT}/ae-mcp/story-reels-dec
ffmpeg -v error -y -i out/film.mp4 -an -c:v copy $S/renders/al_v.mp4 && cd $S && python -X utf8 mix_al.py
ls -la renders/al_*.mp4
