"""Alien pick-up line: only real sound effects under Sam, the trend song (I Was Never There, from its first beat) starts the moment "you" is said; the last half second is the beam again (loop)"""
import json,subprocess,numpy as np,soundfile as sf
from sfx3112 import *
M.N_.update(hiss=485952)
from mixd import verb,bp,hp,db,DB
J='{ROOT}/ae-mcp/block-reels/alien/'; C=json.load(open(J+'work/cuts.json')); D=C[-1]['b']/30; N=int(D*SR); t=np.arange(N)/SR; s=[c['a']/30 for c in C]
def w(i,x): return s[i]+next(q[1] for q in C[i]['words'] if ''.join(z for z in q[0].lower() if z.isalnum())==x)
e=s[4]+C[4]['words'][-1][1]+C[4]['words'][-1][2]+.04; r=lambda x:np.sqrt((x**2).mean())
g=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i','{ROOT}/refs/never/song.wav','-t',str(D),'-ar','48000','-ac','2','-f','f32le','-']),'<f4').reshape(-1,2).astype(float); m=np.zeros((N,2)); i=int(e*SR); m[i:]=g[:N-i]; ref=r(m[i:]); m*=np.clip((D-.02-t)/.35,0,1)[:,None]**.5
y=np.load(J+'sound/voice.npy')[:N]; v=np.zeros((N,2)); v[:len(y)]=y[:,None]; v=hp(v,75); sf.write(J+'work/v0.wav',v,SR,subtype='FLOAT'); subprocess.run(['ffmpeg','-v','error','-y','-i',J+'work/v0.wav','-af','equalizer=f=170:t=q:w=1:g=2,equalizer=f=320:t=q:w=1.2:g=-2,equalizer=f=3400:t=q:w=1:g=2.5,acompressor=threshold=-26dB:ratio=4:attack=4:release=90:makeup=1','-c:a','pcm_f32le',J+'work/v1.wav'],check=True); v=sf.read(J+'work/v1.wav')[0]; v=verb(v*ref*.80/r(v[np.abs(v).max(1)>.02]),.5,.06,400,6000)
H,B,_,_,f,_=M.tools([],D,N); B('rumble',0,s[1],-31,fi=.02); B('buzz',0,s[1],-39,fi=.02); H('whoosh',.10,-15,rate=.7); H('cloth',.9,-22,0,.6)
H('whoosh',s[1],-17); B('buzz',s[1],s[3],-42); [H('mclick',s[1]+.25+.22*k,-20,rate=1.3+.1*(k%3)) for k in range(4)]; H('keys',s[1]+.4,-23,0,1.0)
H('pop',s[2]+.05,-13,rate=1.2); H('pop',w(2,'beautiful')-.08,-13,rate=1.05); H('bark',w(2,'beautiful')+.12,-22,0,.4); q=w(2,'earth'); H('pop',q,-10,rate=.85); H('deep',q+.02,-13); H('cgasp',q+.15,-17,0,.8)
H('whoosh',s[3]+.10,-11); H('thud',s[3]+.25,-5); H('deep',s[3]+.25,-9); B('night',s[3]+.45,e,-34); H('whoosh',w(4,'you')-.05,-19,rate=1.3)
B('rumble',D-1.2,D,-23,fi=.7,fo=.02); B('buzz',D-1.0,D,-33,fi=.6,fo=.02)
f=hp(np.asarray(f,float),34)*ref/db(-15); mix=hp(m+f+v,30); pre=R/'analysis/al_pre2.wav'; out=R/'assets/al_mix2.wav'; sf.write(pre,mix,SR,subtype='FLOAT'); G=-11.5-M.meas(pre)[0]
for _ in range(6):
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(pre),'-af',f'volume={G:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=2:release=60:level=false,aresample=48000','-c:a','pcm_s24le',str(out)],check=True); I,Q=M.meas(out)
    if abs(I+11.5)<.2: break
    G+=-11.5-I
A=np.abs(v).max(1)>.02; print('al LUFS/TP',I,Q,'dur',round(D,2),'song starts',round(e,2),'voice-fx %.1f'%(DB(r(v[A]))-DB(r(f[A]))))
if (R/'renders/al_v.mp4').exists(): subprocess.run(['ffmpeg','-v','error','-y','-i',str(R/'renders/al_v.mp4'),'-i',str(out),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac_mf','-b:a','320k','-shortest','-movflags','+faststart',str(R/'renders/al_m.mp4')],check=True); print('final',M.meas(R/'renders/al_m.mp4'))
for nm,x in(('voice',v),('music',m),('fx',f),('mix',sf.read(out)[0])): print('%6s'%nm,' '.join('%4d'%DB(np.sqrt((x[z*SR//2:(z+1)*SR//2]**2).mean())) for z in range(int(D*2))))
