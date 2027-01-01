"""Captions, a soft glow, a little contrast, the sound, one mp4.  sound/music.wav and sound/fx.wav are mixed in when they exist."""
import json,os,subprocess as sp,sys,cv2,numpy as np; from concurrent.futures import ThreadPoolExecutor; from PIL import Image,ImageDraw,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); sys.path[:0]=[HERE,ROOT]
import story
sys.path.append('{ROOT}/tools'); import fullspeed; fullspeed.on()      # {BRAND}: hidden jobs otherwise run in Windows power saving
W,H=story.WIDTH,story.HEIGHT
def captions(cuts):
    """one or two words at a time, exactly while they are said -> {frame: (text, colour, height, frames since it appeared)}"""
    out={}
    for c in cuts:
        w=c['words']; L=story.LINES[c['i']-1]; base=story.CAST.get(c['who'],story.NARRATOR).get('caption','white'); k=0; txt=c['text'].split()
        while k<len(w):
            t,a,d=w[k]; end_=txt[k][-1] if len(txt)==len(w) else ''; t=t.upper().strip('.,'); first=k
            if k+1<len(w) and end_ not in '.!?' and len(t)+len(w[k+1][0])<=11 and (len(t)<=3 or d<.17 or w[k+1][2]<.144) and w[k+1][1]-a-d<.143: k+=1; t+=' '+w[k][0].upper().strip('.,'); end_=txt[k][-1] if len(txt)==len(w) else ''
            if end_ and end_ in '!?' and t[-1] not in '!?': t+=end_
            stop=min(c['b'],c['a']+round((w[k+1][1] if k+1<len(w) else w[k][1]+w[k][2]+.10)*30)); start=c['a']+round(a*30); k+=1; col=next((story.HIGHLIGHT[q] for q in t.strip('!?').split() if q in story.HIGHLIGHT),base)
            for f in range(start,stop): out[f+1]=(t,col,L.get('y',.63),f-start)
    return out
def look(x):
    x=x.astype(np.float32)/255; s=cv2.resize(x,(270,480),interpolation=cv2.INTER_AREA); l=s.max(2,keepdims=True); b=cv2.GaussianBlur(s*np.clip((l-.80)/.2,0,1),(0,0),7); b=cv2.resize(b,(x.shape[1],x.shape[0]),interpolation=cv2.INTER_LINEAR)
    x=1-(1-x)*(1-b*.16); x=x+(x-.5)*x*(1-x)*.42; g=x.mean(2,keepdims=True); return (np.clip(g+(x-g)*1.04,0,1)*255+.5).astype(np.uint8)
def label(im,c):
    t,col,y,age=c; d=ImageDraw.Draw(im); size=(97 if age==0 else 91 if age==1 else 88)*W/1080; font=ImageFont.truetype(ROOT+'/assets/Montserrat-ExtraBold.ttf',round(size)); st=max(2,round(W*.006)); y=round(H*y)
    d.text((W//2,y+st),t,font=font,fill='black',stroke_width=st+1,stroke_fill='black',anchor='mm'); d.text((W//2,y),t,font=font,fill=col,stroke_width=st,stroke_fill='#0b0a12',anchor='mm'); return im
def grade(x,i,sec):
    """cinema look: violet shadows, warm lights, vignette, big soft bloom"""
    h,w=x.shape[:2]; f=x.astype(np.float32)/255; s_=cv2.resize(f,(w//6,h//6),interpolation=cv2.INTER_AREA); l=s_.max(2,keepdims=True); b=cv2.GaussianBlur(s_*np.clip((l-.80)/.2,0,1),(0,0),8)+.35*cv2.GaussianBlur(s_*np.clip((l-.90)/.10,0,1),(0,0),24); b=cv2.resize(b,(w,h),interpolation=cv2.INTER_LINEAR); f=1-(1-f)*(1-np.clip(b*(.26 if 10<=i<=15 else .16),0,1))
    g=(f@np.array([.3,.59,.11],np.float32))[...,None]; f=f+(1-g)**2*np.array([.020,-.006,.045],np.float32)+g**2*np.array([.030,.012,-.030],np.float32); f=f+(f-.5)*f*(1-f)*.80
    global _V
    try: v=_V
    except NameError: yy,xx=np.mgrid[0:h,0:w]; v=_V=(1-.34*np.clip((((xx/w-.5)/.62)**2+((yy/h-.47)/.66)**2),0,1.3)**1.5)[...,None].astype(np.float32)
    return (np.clip(f*v,0,1)*255+.5).astype(np.uint8)
def radial(x,k,cx=.5,cy=.42,n=7):
    """zoom blur from a point"""
    a=x.astype(np.float32)
    for q in range(1,n): M=cv2.getRotationMatrix2D((W*cx,H*cy),0,1+k*q/n); a+=cv2.warpAffine(x,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    return (a/n).astype(np.uint8)
def split(x,s): return x if s<1 else np.stack([np.roll(x[...,0],s,1),x[...,1],np.roll(x[...,2],-s,1)],2)
def flash(x,w,c=(255,255,255)): return (x+(np.array(c,np.float32)-x.astype(np.float32))*min(1,w)).astype(np.uint8) if w>.01 else x
def rays(x,seed,k,cx=.5,cy=.42,col=(255,255,255)):
    """hand-drawn speed lines round the middle"""
    r=np.random.default_rng(seed); m=np.zeros((H,W),np.uint8)
    for a in r.uniform(0,6.283,70): d0=r.uniform(.52,.80)*W; w=r.uniform(.004,.016); p=lambda d,o:(int(W*cx+d*np.cos(a+o)),int(H*cy+d*np.sin(a+o)*1.25)); cv2.fillConvexPoly(m,np.array([p(d0,0),p(2.2*W,-w),p(2.2*W,w)]),255,cv2.LINE_AA)
    return flash_m(x,m,k,col)
def flash_m(x,m,k,col): a=(m.astype(np.float32)/255*k)[...,None]; return (x*(1-a)+np.array(col,np.float32)*a).astype(np.uint8)
def duo(x,lo,hi,t=.46,inv=False):
    """impact frame: two flat colours"""
    g=(x@np.array([.3,.59,.11],np.float32))/255; g=cv2.GaussianBlur(g.astype(np.float32),(0,0),1.2); m=np.clip((g-t)*14+.5,0,1)[...,None]; m=1-m if inv else m; return (np.array(lo,np.float32)*(1-m)+np.array(hi,np.float32)*m).astype(np.uint8)
def fx(x,f,cuts):
    c=next(q for q in cuts if q['a']<f<=q['b']); i=c['i']; j=f-1-c['a']; n=c['b']-c['a']; sec=j/30; RAW=x; x=grade(x,i,sec)
    if i==4: k=sec-.62; x=split(radial(x,.10*np.exp(-k*5)) if 0<=k<.5 else x,round(12*np.exp(-k*6)) if k>=0 else 0); x=flash(x,.5*np.exp(-k*12),(255,214,190)) if k>=0 else x
    if i==5: p=abs(np.sin(j*1.35)); x=rays(split(x,round(4+5*p)),j//2,.34,.5,.40,(255,236,226)); x=flash(x,.05*p,(255,80,60))
    if i==6 and 7<=j<16: x=split(x,round(10*np.exp(-(j-7)/3)))
    if i==10: k=sec-.55; x=flash(split(x,round(16*np.exp(-k*5))),.62*np.exp(-k*9),(190,140,255)) if k>=0 else x
    if i==11: x=flash(radial(split(x,round(14*np.exp(-sec*4))),.09*np.exp(-sec*3)),.75*np.exp(-sec*9),(214,190,255))
    if i==13: e=(j/n)**3; x=radial(x,.05*e,.5,.40); x=flash(x,.15*max(0,(j-n+4)/4),(230,214,255))
    if i==14:      # one readable impact frame, then its negative (two changes only, no strobe)
        g=cv2.GaussianBlur((RAW@np.array([.3,.59,.11],np.float32)).astype(np.float32),(0,0),1.6); m=np.clip((g-np.percentile(g,54))/10+.5,0,1)[...,None]; neg=j>=5; lo,hi=((244,236,255),(44,10,120)) if neg else ((12,4,30),(255,255,255)); x=(np.array(lo,np.float32)*(1-m)+np.array(hi,np.float32)*m).astype(np.uint8); x=rays(x,j//3+50,.9,.62,.52,(44,10,120) if neg else (255,255,255))
    if i==15: x=radial(split(x,round(20*np.exp(-sec*3))),.15*np.exp(-sec*2.6),.5,.45); x=rays(x,j//2+9,.42*np.exp(-sec*2.4),.5,.45); x=flash(x,.85*np.exp(-sec*9))
    if i==16: k=sec-.62; x=flash(split(x,round(12*np.exp(-k*6))),.6*np.exp(-k*10)) if k>=0 else x
    return np.ascontiguousarray(x)
def main():
    cuts=json.load(open(ROOT+'/work/cuts.json',encoding='utf-8')); n=cuts[-1]['b']; caps=captions(cuts); os.makedirs(ROOT+'/out',exist_ok=True); src=ROOT+'/work/frames'; miss=[f for f in range(1,n+1) if not os.path.exists(f'{src}/{f:05}.png')]
    if miss: sys.exit(f'{len(miss)} frames are not rendered yet, first is {miss[0]}. Run: python run.py render')
    tracks=[ROOT+'/sound/speech.wav']+[p for p in(ROOT+'/sound/music.wav',ROOT+'/sound/fx.wav') if os.path.exists(p)]; k=len(tracks); vol=[1,.30,.8]
    mix=''.join(f'[{i+1}:a]aresample=48000,aformat=channel_layouts=stereo,volume={1 if i==0 else (.30 if "music" in p else .8)}[a{i}];' for i,p in enumerate(tracks))+''.join(f'[a{i}]' for i in range(k))+f'amix=inputs={k}:duration=first:normalize=0,loudnorm=I=-14.5:TP=-1.5:LRA=7,aresample=48000[a]'
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-framerate','30','-i','-']+sum([['-i',p] for p in tracks],[])+['-filter_complex',mix,'-map','0:v','-map','[a]','-c:v','libx264','-preset','fast','-crf','16','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-t',f'{n/30:.4f}','-movflags','+faststart',ROOT+'/out/film.mp4']
    def one(f): im=Image.fromarray(fx(np.asarray(Image.open(f'{src}/{f:05}.png').convert('RGB')),f,cuts)); return (label(im,caps[f]) if f in caps else im).tobytes()
    p=sp.Popen(cmd,stdin=sp.PIPE); sp.run([sys.executable,'{ROOT}/tools/fullspeed.py',str(p.pid)],stdout=sp.DEVNULL)
    with ThreadPoolExecutor(6) as ex:
        for a in range(1,n+1,24): [p.stdin.write(b) for b in ex.map(one,range(a,min(n,a+23)+1))]
    p.stdin.close(); assert p.wait()==0; print('  out/film.mp4',round(n/30,2),'s')
if __name__=='__main__': main()
