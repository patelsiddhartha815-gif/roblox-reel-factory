"""Take the "AI look" off a rendered motion graphic: steppy motion + a living paper grain.

  python -X utf8 deslop.py in.mp4 out.mp4 [--fps 15] [--tex-fps 6] [--opacity 0.35] [--texture paper.png]

= the After Effects recipe: Posterize Time 12-18 on the graphic; paper texture with Offset + wiggle,
Motion Tile (mirror edges), Posterize Time 5-8, blend Multiply, low opacity. Audio is copied untouched.
For drawn/graphic work only. NOT for real footage, talking heads, or a finished beat-cut film (stepping to
15 fps can move a cut by up to 2 frames at 30 fps): run it on the graphic layer before it is cut in.
"""
import argparse, os, subprocess, tempfile
import numpy as np
from PIL import Image, ImageFilter

def probe(p):
    o = subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,r_frame_rate',
                        '-of','csv=p=0',p],capture_output=True,text=True,check=True).stdout.strip().split(',')
    return int(o[0]), int(o[1]), o[2]

def paper(w, h):
    r = np.random.default_rng(7); a = np.zeros((h, w), np.float32)
    for div, amp, blur in ((1, 10, .6), (3, 9, 1), (24, 7, 2)):          # fine grain, fibres, cloudy unevenness
        n = Image.fromarray(r.integers(0, 256, (h//div+1, w//div+1), np.uint8)).resize((w, h), Image.BICUBIC)
        n = np.asarray(n.filter(ImageFilter.GaussianBlur(blur)), np.float32); a += (n-n.mean())/(n.std()+1e-6)*amp
    return Image.fromarray(np.clip(226+a, 0, 255).astype(np.uint8))

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument('src'); a.add_argument('out'); a.add_argument('--fps', type=float, default=15)
a.add_argument('--tex-fps', type=float, default=6); a.add_argument('--opacity', type=float, default=.35)
a.add_argument('--texture'); a = a.parse_args()
if os.path.abspath(a.src) == os.path.abspath(a.out): raise SystemExit('out must differ from in')
w, h, rate = probe(a.src)
with tempfile.TemporaryDirectory() as tmp:
    t = (Image.open(a.texture).convert('L').resize((w, h)) if a.texture else paper(w, h))
    m = Image.new('L', (w*2, h*2))                                        # mirrored 2x2 tile: no visible borders
    fx, fy = t.transpose(Image.FLIP_LEFT_RIGHT), t.transpose(Image.FLIP_TOP_BOTTOM)
    for im, pos in ((t,(0,0)), (fx,(w,0)), (fy,(0,h)), (fx.transpose(Image.FLIP_TOP_BOTTOM),(w,h))): m.paste(im, pos)
    tex = os.path.join(tmp, 'tex.png'); m.save(tex)
    k = f'floor(t*{a.tex_fps})'
    fc = (f"[0:v]fps={a.fps},fps={rate},format=gbrp[v];"
          f"[1:v]fps={rate},crop={w}:{h}:'mod({k}*7919,{w})':'mod({k}*5779,{h})',format=gbrp[t];"
          f"[v][t]blend=all_mode=multiply:all_opacity={a.opacity}:shortest=1,format=yuv420p[o]")
    subprocess.run(['ffmpeg','-v','error','-y','-i',a.src,'-loop','1','-i',tex,'-filter_complex',fc,'-map','[o]','-map','0:a?',
                    '-c:v','libx264','-crf','16','-preset','medium','-c:a','copy','-movflags','+faststart',a.out],check=True)
print('wrote', a.out)
