"""mixd.py: shared directed mix (from mix_kn.py). mix_<id>.py calls run(k, build) ; build(X) adds sounds and returns (bright env points, dark env points, [silence windows], [(name,a,b) level checks])"""
import json,subprocess,sys,numpy as np,soundfile as sf
from scipy.signal import butter,sosfiltfilt,fftconvolve
from scipy.ndimage import uniform_filter1d
import mix_base as M, mix2 as X2
R=M.R; SR=48000; db=lambda g:10**(g/20); DB=lambda x:20*np.log10(x+1e-9)
M.N_.update(heart=688735,buzz=173562,lock=418846,keys=390324,rise=545798,rise2=683667,rboom=879264)
bp=lambda x,a,b,o=2: sosfiltfilt(butter(o,[a/(SR/2),b/(SR/2)],btype='band',output='sos'),x,axis=0)
hp=lambda x,a,o=2: sosfiltfilt(butter(o,a/(SR/2),btype='high',output='sos'),x,axis=0)
rms=lambda x:np.sqrt((x[np.abs(x).max(1)>.02]**2).mean())
def pan(x,p): m=x.mean(1); a=(p+1)*np.pi/4; return np.stack([m*np.cos(a),m*np.sin(a)],1)*1.41
def verb(x,t=1.1,wet=.25,lo=300,hi=4500,seed=1):
    g=np.random.default_rng(seed); n=int(t*SR); ir=g.normal(size=(n,2))*np.exp(-np.arange(n)/SR*6.9/t)[:,None]; ir[:int(.012*SR)]=0; ir=bp(ir,lo,hi); ir/=np.sqrt((ir**2).sum(0)); return x+np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in(0,1)],1)*wet
class Ctx: pass
def run(k,build,voices,duck=(.30,.42),mus=-1.2):
    TL=json.load(open(R/f'analysis/tl_{k}.json')); S=TL['sentences']; D=TL['dur']; N=int(D*SR); c=Ctx(); c.S,c.D,c.N=S,D,N; H,B,_,_,fx,_=M.tools(S,D,N)
    cl=lambda s:''.join(q for q in s.lower() if q.isalpha())
    def w(i,word,n=1): return [x['s'] for x in S[i]['words'] if cl(x['w'])==word][n-1]
    c.w=w; c.sh=lambda i:(S[i]['shot_s'],S[i]['shot_e']); c.H,c.B=H,B; c.extra=np.zeros((N,2))
    def bus():
        h,b,_,_,o,_=M.tools(S,D,N); return h,b,o
    c.bus=bus; c.end=lambda i:S[i]['words'][-1]['e']
    def comp(x,extra=''):
        a=R/f'analysis/{k}_c0.wav'; b=R/f'analysis/{k}_c1.wav'; sf.write(a,x,SR,subtype='FLOAT'); subprocess.run(['ffmpeg','-v','error','-y','-i',str(a),'-af',extra+'acompressor=threshold=-26dB:ratio=4:attack=4:release=90:knee=4:makeup=1','-c:a','pcm_f32le',str(b)],check=True); return sf.read(b)[0]
    EQ='equalizer=f=170:t=q:w=1:g=2,equalizer=f=320:t=q:w=1.2:g=-2,equalizer=f=3400:t=q:w=1:g=2.5,equalizer=f=9500:t=q:w=.8:g=2,'
    v=np.zeros((N,2))
    for n,o in voices.items():
        x=np.repeat(sf.read(R/f'assets/{k}_vo_{n}.wav')[0][:N,None],2,1); x=np.pad(x,((0,N-len(x)),(0,0))); x=comp(hp(x,o.get('hp',75)),EQ); x*=db(o.get('g',-20))/rms(x)
        if 'pan' in o: x=pan(x,o['pan'])
        if o.get('close'): d=int(.013*SR); x=np.stack([x[:,0]*1.18,np.r_[np.zeros(d),x[:-d,0]]*.62],1)
        v+=verb(x,*o.get('verb',(.5,.07,400,6000)))
    c.env=lambda p:db(np.interp(np.arange(N)/SR,*zip(*p)))[:,None]
    r=build(c); fx*=db(r.get('fxg',0)); duck=r.get('duck',duck); br=X2.music(D+2,r.get('bs',1.2),False)[:N]; dk=X2.music(D+2,r.get('ds',.82),True)[:N]
    for t in r.get('dive',[]):      # tape-stop of the bright song
        i0=int(t*SR); ln=min(int(.9*SR),N-i0); pos=np.cumsum(np.linspace(1,.12,ln)); dv=np.stack([np.interp(i0+pos,np.arange(N),br[:,q]) for q in(0,1)],1)*np.linspace(1,0,ln)[:,None]**1.2; g0=c.env(r['bright'])[max(0,i0-10)]; c.extra[i0:i0+ln]+=0; dvb=np.zeros((N,2)); dvb[i0:i0+ln]=dv*g0; r.setdefault('_dv',[]).append(dvb)
    m=br*c.env(r['bright'])+dk*c.env(r['dark'])
    for q in r.get('_dv',[]): m+=q
    ref=DB(np.median([np.sqrt((v[i:i+SR]**2).mean()) for i in range(0,N-SR,SR//2)])); m*=db(ref+mus); fx=hp(fx,40)
    for a,b in r.get('silence',[]):      # nothing but air just before a hit
        g=np.ones(N); i,j=int(a*SR),int(b*SR); f=int(.07*SR); g[i:i+f]=np.linspace(1,.0,f); g[i+f:j]=0; fx*=g[:,None]; m*=g[:,None]
    ve=uniform_filter1d((np.abs(v).max(1)>.015).astype(float),int(.12*SR))[:,None]; m*=1-duck[0]*ve; fx*=1-duck[1]*ve
    mix=hp(v+m+fx+c.extra,42); t=int(.012*SR); mix[-t:]*=np.linspace(1,0,t)[:,None]
    pre=R/f'analysis/{k}_pre2.wav'; out=R/f'assets/{k}_mix2.wav'; sf.write(pre,mix,SR,subtype='FLOAT'); G=-11-M.meas(pre)[0]
    for _ in range(6):
        subprocess.run(['ffmpeg','-v','error','-y','-i',str(pre),'-af',f'volume={G:.2f}dB,aresample=192000,alimiter=limit=0.84:attack=2:release=60:level=false,aresample=48000','-c:a','pcm_s24le',str(out)],check=True); I,P=M.meas(out)
        if abs(I+11)<.2: break
        G+=-11-I
    A=np.abs(v).max(1)>.02; q=lambda x:DB(np.sqrt((x[A]**2).mean())); print(k,'LUFS/TP',I,P,'| voice-music %.1f voice-sfx %.1f'%(q(v)-q(m),q(v)-q(fx+c.extra)))
    y=sf.read(out)[0]; L=lambda a,b:DB(np.sqrt((y[int(a*SR):int(b*SR)]**2).mean())); print(' | '.join('%s %.1f'%(n,L(a,b)) for n,a,b in [('hook',0,.6)]+r.get('check',[])))
    if (R/f'renders/{k}_v.mp4').exists() and 'audio' not in sys.argv:
        subprocess.run(['ffmpeg','-v','error','-y','-i',str(R/f'renders/{k}_v.mp4'),'-i',str(out),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac_mf','-b:a','320k','-shortest','-movflags','+faststart',str(R/f'renders/{k}_m.mp4')],check=True); print('final',M.meas(R/f'renders/{k}_m.mp4'))
    for nm,x in(('voice',v),('music',m),('fx',fx+c.extra)): print('%7s'%nm,' '.join('%4d'%DB(np.sqrt((x[i*SR:(i+1)*SR]**2).mean())) for i in range(int(D))))
