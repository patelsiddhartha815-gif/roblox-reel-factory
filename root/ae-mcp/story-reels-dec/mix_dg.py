"""Dadi long version: song low under Sam, tape-stop when she does not come out, night air + clock in the quiet part, riser, full song for the dance (drums back at midnight), ducked for the last two lines, ends on a beat with a ring-out"""
import json,subprocess,numpy as np,soundfile as sf
from sfx3112 import *
from mixd import verb,bp,hp,db,DB
J='{ROOT}/ae-mcp/block-reels/dadi2/'; C=json.load(open(J+'work/cuts.json')); k=json.load(open(J+'work/k.json')); T0=k['K']/30; P=.484; D=C[-1]['b']/30; N=int(D*SR); t=np.arange(N)/SR; G=lambda b:T0+b*P; s=[c['a']/30 for c in C]
def w(i,x): return s[i]+next(q[1] for q in C[i]['words'] if ''.join(z for z in q[0].lower() if z.isalnum())==x)
m=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-ss',f'{60.30-T0:.4f}','-t',str(D+.5),'-i','{ROOT}/refs/DhjwaHaNNUE/song/1h1aA9lYCaM.wav','-ar','48000','-ac','2','-f','f32le','-']),'<f4').reshape(-1,2).astype(float)[:N]
r=lambda x:np.sqrt((x**2).mean()); ref=r(m[int(G(8)*SR):int(G(32)*SR)]); stop=w(6,'didnt'); D1=G(8); end=G(k['end']); lastA,lastB=s[17]+.2,s[18]+C[18]['words'][-1][1]+C[18]['words'][-1][2]
gv=db(np.interp(t,[0,.12,stop-.01,stop,D1-.01,D1,lastA-.1,lastA+.05,lastB,lastB+.12],[-9,-14,-14,-90,-90,0,0,-11,-11,0]))[:,None]; o=m.copy(); m=m*gv
i0=int(stop*SR); L=int(.8*SR); pos=np.cumsum(np.linspace(1,.1,L)); dv=np.stack([np.interp(i0+pos,np.arange(N),o[:,c]) for c in(0,1)],1)*np.linspace(1,0,L)[:,None]**1.2*db(-9); m[i0:i0+L]+=dv
m=m*np.clip((end+.14-t)/.05,0,1)[:,None]; m=np.where((t>end-1)[:,None],verb(m,1.6,.6),m)
y=np.load(J+'sound/voice.npy')[:N]; v=np.zeros((N,2)); v[:len(y)]=y[:,None]; v=hp(v,75); sf.write(J+'work/v0.wav',v,SR,subtype='FLOAT'); subprocess.run(['ffmpeg','-v','error','-y','-i',J+'work/v0.wav','-af','equalizer=f=170:t=q:w=1:g=2,equalizer=f=320:t=q:w=1.2:g=-2,equalizer=f=3400:t=q:w=1:g=2.5,acompressor=threshold=-26dB:ratio=4:attack=4:release=90:makeup=1','-c:a','pcm_f32le',J+'work/v1.wav'],check=True); v=sf.read(J+'work/v1.wav')[0]; v=verb(v*ref*.92/r(v[np.abs(v).max(1)>.02]),.5,.06,400,6000)
H,Bd,_,_,f,_=M.tools([],D,N); q=w(0,'contagious'); H('pop',q-.05,-15,rate=1.2); H('stretch',w(1,'feet')-.1,-19,0,.4,rate=1.3); [H('boots',w(1,'feet')+.25+.24*z,-19,0,.2) for z in range(4)]
H('pop',w(3,'two')-.05,-15,rate=.9); H('kids',w(3,'two')+.4,-26,0,1.4,fo=.5); H('deep',w(4,'gap'),-15); H('rise',w(4,'gap'),-28,0,.7) if False else None
Bd('night',stop+.3,D1-.1,-37); [H('tick',stop+.55+z,-27,0,.3) for z in np.arange(0,D1-stop-1.0,1.0)]; H('breath',s[7]+.35,-24,0,1.0,rate=.9); H('deep',s[8]+.1,-17); [H('boots',s[9]+.35+z,-19,0,.25) for z in(0,.35)]; H('deep',w(9,'stood')+.05,-14); H('whoosh',D1-.12,-13); H('deep',D1,-8)
for b in(14,20,24): H('whoosh',G(b),-12)
H('pop',G(16),-9,rate=1.25); H('yay',G(18)+.4,-21,0,2.4,fo=.8); [H('click',G(b)+.02,-20) for b in(20,21,22,23)]; H('deep',G(24),-8); H('fw',G(24)+.35,-17,0,2.2,fo=.8); H('fwm',G(25)+.5,-20,0,4.5,fo=1.2); H('yay',G(25),-19,0,3.6,fo=1.2)
H('breath',lastB+.1,-17,0,.7,rate=1.2); H('deep',end,-9); f=hp(np.asarray(f,float),40)*ref/db(-15); mix=hp(m+f+v,32); x=int(.02*SR); mix[-x:]*=np.linspace(1,0,x)[:,None]
pre=R/'analysis/dg_pre2.wav'; out=R/'assets/dg_mix2.wav'; sf.write(pre,mix,SR,subtype='FLOAT'); g=-11-M.meas(pre)[0]
for _ in range(6):
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(pre),'-af',f'volume={g:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=2:release=60:level=false,aresample=48000','-c:a','pcm_s24le',str(out)],check=True); I,Q=M.meas(out)
    if abs(I+11)<.2: break
    g+=-11-I
A=np.abs(v).max(1)>.02; print('dg LUFS/TP',I,Q,'dur',round(D,2),'voice-music %.1f voice-fx %.1f'%(DB(r(v[A]))-DB(r(m[A])),DB(r(v[A]))-DB(r(f[A]))))
if (R/'renders/dg_v.mp4').exists(): subprocess.run(['ffmpeg','-v','error','-y','-i',str(R/'renders/dg_v.mp4'),'-i',str(out),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac_mf','-b:a','320k','-shortest','-movflags','+faststart',str(R/'renders/dg_m.mp4')],check=True); print('final',M.meas(R/'renders/dg_m.mp4'))
for nm,x in(('voice',v),('music',m),('fx',f),('mix',sf.read(out)[0])): print('%6s'%nm,' '.join('%4d'%DB(np.sqrt((x[z*SR:(z+1)*SR]**2).mean())) for z in range(int(D))))
