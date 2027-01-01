"""slow.py <in.mp4> <out.mp4> <factor .80-.95> : slows a finished reel. Every frame is kept (30 fps -> 30*factor fps, so no doubled frames), voice and music keep their pitch, everything stays in sync.
the owner, 27 Dec 2026: viewers said they cannot follow, the reels run too fast. Target 165-180 words a minute."""
import sys,subprocess,os,re
a,b,f=sys.argv[1],sys.argv[2],float(sys.argv[3]); fps=round(30*f,3)
AF=f'rubberband=tempo={f}:pitchq=quality:transients=crisp:formant=preserved'; lim=lambda g:f'{AF},volume={g}dB,aresample=192000,alimiter=limit=0.82:level=0:attack=2:release=60,aresample=48000'
def I(x,af='anull'): r=subprocess.run(['ffmpeg','-hide_banner','-i',x,'-vn','-af',af+',ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+)',r)[-1]),float(re.findall(r'Peak:\s+(-?[\d.]+)',r)[-1])
want=I(a)[0]; g=0.0
for _ in range(3): g+=want-I(a,lim(round(g,2)))[0]     # same loudness as the original
ac=['-c:a','aac_mf','-b:a','320k','-movflags','+faststart']; t=b+'.t.mp4'
if '--audio' in sys.argv: subprocess.run(['ffmpeg','-v','error','-y','-i',b,'-i',a,'-map','0:v','-map','1:a','-c:v','copy','-af',lim(round(g,2)),*ac,t],check=True)
else: subprocess.run(['ffmpeg','-v','error','-y','-i',a,'-filter_complex',f'[0:v]settb=1/90000,setpts=N/({fps})/TB[v];[0:a]{lim(round(g,2))}[a]','-map','[v]','-map','[a]','-r',str(fps),'-c:v','libx264','-preset','fast','-crf','15','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',*ac,t],check=True)
os.replace(t,b); print(os.path.basename(b),'fps',fps,'gain %.1f'%g,'LUFS, peak: was',I(a),'now',I(b))
