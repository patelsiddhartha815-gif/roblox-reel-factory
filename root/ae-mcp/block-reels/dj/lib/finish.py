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
def trend(cuts):
    """frame -> (rows of words, row and word that is new, age) for the Hindi lines"""
    T0=json.load(open(ROOT+'/work/t0.json'))['T0']; out={}
    for g in story.CAPS:
        end=g[-1]; W_=g[:-1]
        for f in range(round((T0+W_[0][0])*30),round((T0+end)*30)):
            t=f/30-T0+.017; rows=[[]]; k=[w for w in W_ if w[0]<=t]
            if not k: continue
            for w in W_:
                if len(w)>2: rows.append([])
                rows[-1].append((w[1],w in k,w is k[-1]))
            out[f+1]=(rows,round((t-k[-1][0])*30))
    return out
def tlabel(im,c):
    rows,age=c; k=W/1080; st=max(2,round(8*k)); base=94
    for i,r in enumerate(rows):
        sz=base; F=lambda z:ImageFont.truetype(ROOT+'/assets/Montserrat-ExtraBold.ttf',round(z*k))
        while sum(F(sz).getlength(w[0]) for w in r)+(len(r)-1)*32*k>800*k: sz-=2
        x=W/2-(sum(F(sz).getlength(w[0]) for w in r)+(len(r)-1)*32*k)/2; y=H*.745+(i-(len(rows)-1)/2+.5)*116*k
        for t,on,new in r:
            w=F(sz).getlength(t)
            if on:
                q=1+(.22,.13,.05)[age] if new and 0<=age<3 else 1; f=F(sz*q); col='#FFE21A' if new else 'white'
                if new:
                    g=Image.new('L',(W//4,H//4),0); ImageDraw.Draw(g).text(((x+w/2)/4,y/4),t,font=F(sz*q/4),fill=255,anchor='mm',stroke_width=3); a=np.asarray(g); g=Image.fromarray(cv2.resize(cv2.GaussianBlur(a,(0,0),7),(W,H))).point(lambda v:int(v*.55)); im.paste((255,150,0),(0,0),g)
                d=ImageDraw.Draw(im); d.text((x+w/2,y+6*k),t,font=f,fill='black',stroke_width=st+1,stroke_fill='black',anchor='mm'); d.text((x+w/2,y),t,font=f,fill=col,stroke_width=st,stroke_fill='#0b0a12',anchor='mm')
            x+=w+32*k
    return im
def fx(x,f,cuts):
    """DJ reel: punch on the beat, colour split; frozen = cold and grey; scratch = the picture is dragged like the record; white flash on the big hits"""
    from tmap import strokes,B
    DR=json.load(open(ROOT+'/work/t0.json'))['T0']; r=((f-1)/30-DR)/B; c=next(q for q in cuts if q['a']<f<=q['b']); i=c['i']; j=f-1-c['a']; z=1; s=0; dx=0; w=0; g=0
    if r>=-.02 and not 8.2<r<11.98 and not 14<=r<18 and not 23.9<r<31.98: e=np.exp(-((r+.04)%1)*B*30/3.0)*(1.5 if int(r+.04)%2==0 else .8); z+=.024*e; s=round(5*e)
    for h,k in((0,1.0),(12,1.0),(18,.7),(32,1.25),(38,.7),(40,.8)):
        q=(r-h)*B*30
        if -.6<q<6: e=np.exp(-max(0,q)/2.2)*k; z+=.07*e; s+=round(12*e); w=max(w,(.62,.32,.12)[int(max(0,q))]*k if q<2.99 else 0)
    if 8.2<=r<12: g=min(1,(r-8.2)/.35)*(1 if r<11.93 else 0)
    if 14<=r<18: v=float(strokes(r)-strokes(r-.06))/.06; dx=int(np.clip(round(26*v),-36,36)); s=min(7,s+round(abs(v)*4)); z+=.075  # never further than the zoom margin (no mirrored edge), a small split so faces stay readable
    if i in(11,12,13,14) and j<3: z+=(.10,.05,.02)[j]
    if z>1.002: M=cv2.getRotationMatrix2D((W/2,H*.45),0,z); x=cv2.warpAffine(x,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    if dx: M=np.float32([[1,0,dx],[0,1,0]]); x=cv2.warpAffine(x,M,(W,H),borderMode=cv2.BORDER_REFLECT)
    if s>0: x=np.stack([np.roll(x[...,0],s,1),x[...,1],np.roll(x[...,2],-s,1)],2)
    tn=story.TINT.get(i,'none') if j<7 else 'none'
    if tn!='none':
        q=(x@np.array([.30,.59,.11],np.float32))/255; q=np.clip((q-.5)*1.25+.5,0,1)[...,None]; lo,hi=dict(bw=((6,6,10),(255,255,255)),red=((26,0,8),(255,118,128)),purple=((22,4,40),(214,150,255)))[tn]; x=(np.array(lo,np.float32)*(1-q)+np.array(hi,np.float32)*q).astype(np.uint8)
    if g>0: q=(x@np.array([.30,.59,.11],np.float32))[...,None]; y=q*np.array([.80,.95,1.16],np.float32); x=np.clip(x*(1-.80*g)+y*.80*g,0,255).astype(np.uint8)
    if w: x=(x+(255-x.astype(np.float32))*min(.85,w)).astype(np.uint8)
    return np.ascontiguousarray(x)
def main():
    cuts=json.load(open(ROOT+'/work/cuts.json',encoding='utf-8')); n=cuts[-1]['b']; caps=captions(cuts); tcap=trend(cuts); os.makedirs(ROOT+'/out',exist_ok=True); src=ROOT+'/work/frames'; miss=[f for f in range(1,n+1) if not os.path.exists(f'{src}/{f:05}.png')]
    if miss: sys.exit(f'{len(miss)} frames are not rendered yet, first is {miss[0]}. Run: python run.py render')
    tracks=[ROOT+'/sound/speech.wav']+[p for p in(ROOT+'/sound/music.wav',ROOT+'/sound/fx.wav') if os.path.exists(p)]; k=len(tracks); vol=[1,.30,.8]
    mix=''.join(f'[{i+1}:a]aresample=48000,aformat=channel_layouts=stereo,volume={1 if i==0 else (.30 if "music" in p else .8)}[a{i}];' for i,p in enumerate(tracks))+''.join(f'[a{i}]' for i in range(k))+f'amix=inputs={k}:duration=first:normalize=0,loudnorm=I=-14.5:TP=-1.5:LRA=7,aresample=48000[a]'
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-framerate','30','-i','-']+sum([['-i',p] for p in tracks],[])+['-filter_complex',mix,'-map','0:v','-map','[a]','-c:v','libx264','-preset','fast','-crf','16','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-t',f'{n/30:.4f}','-movflags','+faststart',ROOT+'/out/film.mp4']
    def one(f):
        im=Image.fromarray(fx(look(np.asarray(Image.open(f'{src}/{f:05}.png').convert('RGB'))),f,cuts)); return (tlabel(im,tcap[f]) if f in tcap else label(im,caps[f]) if f in caps else im).tobytes()
    p=sp.Popen(cmd,stdin=sp.PIPE); sp.run([sys.executable,'{ROOT}/tools/fullspeed.py',str(p.pid)],stdout=sp.DEVNULL)
    with ThreadPoolExecutor(6) as ex:
        for a in range(1,n+1,24): [p.stdin.write(b) for b in ex.map(one,range(a,min(n,a+23)+1))]
    p.stdin.close(); assert p.wait()==0; print('  out/film.mp4',round(n/30,2),'s')
if __name__=='__main__': main()
