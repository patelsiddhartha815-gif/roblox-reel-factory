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
def main():
    cuts=json.load(open(ROOT+'/work/cuts.json',encoding='utf-8')); n=cuts[-1]['b']; caps=captions(cuts); os.makedirs(ROOT+'/out',exist_ok=True); src=ROOT+'/work/frames'; miss=[f for f in range(1,n+1) if not os.path.exists(f'{src}/{f:05}.png')]
    if miss: sys.exit(f'{len(miss)} frames are not rendered yet, first is {miss[0]}. Run: python run.py render')
    tracks=[ROOT+'/sound/speech.wav']+[p for p in(ROOT+'/sound/music.wav',ROOT+'/sound/fx.wav') if os.path.exists(p)]; k=len(tracks); vol=[1,.30,.8]
    mix=''.join(f'[{i+1}:a]aresample=48000,aformat=channel_layouts=stereo,volume={1 if i==0 else (.30 if "music" in p else .8)}[a{i}];' for i,p in enumerate(tracks))+''.join(f'[a{i}]' for i in range(k))+f'amix=inputs={k}:duration=first:normalize=0,loudnorm=I=-14.5:TP=-1.5:LRA=7,aresample=48000[a]'
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-framerate','30','-i','-']+sum([['-i',p] for p in tracks],[])+['-filter_complex',mix,'-map','0:v','-map','[a]','-c:v','libx264','-preset','fast','-crf','16','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-t',f'{n/30:.4f}','-movflags','+faststart',ROOT+'/out/film.mp4']
    def one(f): im=Image.fromarray(look(np.asarray(Image.open(f'{src}/{f:05}.png').convert('RGB')))); return (label(im,caps[f]) if f in caps else im).tobytes()
    p=sp.Popen(cmd,stdin=sp.PIPE); sp.run([sys.executable,'{ROOT}/tools/fullspeed.py',str(p.pid)],stdout=sp.DEVNULL)
    with ThreadPoolExecutor(6) as ex:
        for a in range(1,n+1,24): [p.stdin.write(b) for b in ex.map(one,range(a,min(n,a+23)+1))]
    p.stdin.close(); assert p.wait()==0; print('  out/film.mp4',round(n/30,2),'s')
if __name__=='__main__': main()
