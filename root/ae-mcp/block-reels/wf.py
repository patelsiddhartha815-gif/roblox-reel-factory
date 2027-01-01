"""wf.py <reel> <id> <rule number>: 16:9 pictures + captions + free-music sound -> {HOME}/block-work/wide/seg/<nn>_<reel>.mp4 (a missing even picture = the one before it)"""
import sys,os,json,subprocess,numpy as np,cv2; from PIL import Image,ImageDraw,ImageFont; from concurrent.futures import ThreadPoolExecutor
d,i,n=sys.argv[1:4]; B='{ROOT}/ae-mcp/block-reels/'; os.chdir(B+d); sys.path[:0]=['.','lib','{ROOT}/tools']; import fullspeed; fullspeed.on(); import finish,story
W,H=1920,1080; C=json.load(open('work/cuts.json',encoding='utf-8')); N=C[-1]['b']; caps=finish.captions(C); S=f'{HOME}/block-work/wide/{d}'; o='{HOME}/block-work/wide/seg'; os.makedirs(o,exist_ok=True); F=lambda z:ImageFont.truetype('assets/Montserrat-ExtraBold.ttf',z); have={int(f[:5]) for f in os.listdir(S) if f[:5].isdigit()}
def look(x):
    x=x.astype(np.float32)/255; s=cv2.resize(x,(480,270),interpolation=cv2.INTER_AREA); l=s.max(2,keepdims=True); b=cv2.resize(cv2.GaussianBlur(s*np.clip((l-.80)/.2,0,1),(0,0),7),(W,H)); x=1-(1-x)*(1-b*.16); x=x+(x-.5)*x*(1-x)*.42; g=x.mean(2,keepdims=True); return (np.clip(g+(x-g)*1.04,0,1)*255+.5).astype(np.uint8)
finish.W,finish.H=W,H
def LOOK(f,x):      # zed, dadi2, alien ... have their own effects (impact frames, whip pans): the same ones, wide
    if d=='zed': return finish.fx(x,f,C)
    x=look(x); return finish.fx(x,f,C) if d in('dadi2','alien','lightning','dj') and hasattr(finish,'fx') else x
sys.path.append('{ROOT}/ae-mcp/block-reels'); from tween import mid; cv2.setNumThreads(2); CUT={c['b'] for c in C}
def raw(f):
    k=f
    while k not in have and k>1: k-=1
    x=np.asarray(Image.open(f'{S}/{k:05}.jpg').convert('RGB')); return cv2.resize(x[36:1044,64:1856],(W,H),interpolation=cv2.INTER_CUBIC) if d in('hide','glow','box','chair','midnight','flat') else x      # the walls of these rooms end at the very edge of the wide picture
def over(x,f):
    im=Image.fromarray(x); dr=ImageDraw.Draw(im)
    if f in caps: t,c,y,a=caps[f]; z=(78,74,72)[min(a,2)]; dr.text((W//2,H*.885+4),t,font=F(z),fill='black',stroke_width=7,stroke_fill='black',anchor='mm'); dr.text((W//2,H*.885),t,font=F(z),fill=c,stroke_width=6,stroke_fill='#0b0a12',anchor='mm')
    return im,dr
def card(dr,t):      # the rule card, top left, slides in and out (t = frames of 30 a second)
    if t<=54 and int(n)>0: e=max(0,min(1,t/7)*min(1,(55-t)/7)); e=1-(1-e)**3; x=-460+520*e; dr.rounded_rectangle((x,56,x+400,176),26,fill='#FFE21A'); dr.text((x+200,116),f'RULE {n}',font=F(74),fill='#14101f',anchor='mm')
def one(f):
    """two pictures: f and the one between f and f+1 (60 a second, the owner 1 Jan); never across a cut"""
    a=raw(f); im,dr=over(LOOK(f,a),f); card(dr,f); o=im.tobytes()
    if f in CUT or f>=N: m=a
    else: m=mid(a,raw(f+1))
    im,dr=over(LOOK(f,m),f); card(dr,f+.5); return o+im.tobytes()
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-framerate','60','-i','-','-i',f'{ROOT}/ae-mcp/story-reels-dec/assets/{i}_wide.wav','-map','0:v','-map','1:a','-c:v','libx264','-preset','faster','-crf','18','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac_mf','-b:a','256k','-ar','48000','-t',f'{N/30:.4f}',f'{o}/{int(n):02}_{d}.mp4'],stdin=subprocess.PIPE)
with ThreadPoolExecutor(4) as ex:
    for a in range(1,N+1,16): [p.stdin.write(b) for b in ex.map(one,range(a,min(N,a+15)+1))]
p.stdin.close(); print(d,'seg',p.wait(),N)
