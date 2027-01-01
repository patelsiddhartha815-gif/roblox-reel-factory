cd {ROOT}/ae-mcp/block-reels/glow
S={ROOT}/ae-mcp/story-reels-dec
ffmpeg -v error -y -i out/film.mp4 -an -c:v copy $S/renders/gl_v.mp4 && cd $S && python -X utf8 mix_gl.py
ls -la renders/gl_*.mp4
