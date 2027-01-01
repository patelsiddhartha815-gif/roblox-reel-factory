cd {ROOT}/ae-mcp/block-reels/flat
S={ROOT}/ae-mcp/story-reels-dec
ffmpeg -v error -y -i out/film.mp4 -an -c:v copy $S/renders/fp_v.mp4 && cd $S && python -X utf8 mix_fp.py
ls -la renders/fp_*.mp4
