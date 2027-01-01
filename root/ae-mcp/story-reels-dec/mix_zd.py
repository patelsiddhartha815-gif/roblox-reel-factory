"""ZED 1: whisper-quiet street, the clock rings (real old telephone + bell), the song's quiet start creeps in when the pillow is taken, its drop lands when Zed rises; everything stops for the finger, then the snooze hit"""
import json,subprocess,numpy as np,soundfile as sf
from sfx3112 import *
M.N_.update(hiss=485952)
from mixd import verb,bp,hp,db,DB
import mix2 as X2
from scipy.signal import butter,sosfiltfilt
J='{ROOT}/ae-mcp/block-reels/zed/'; C=json.load(open(J+'work/cuts.json')); D=C[-1]['b']/30; N=int(D*SR); t=np.arange(N)/SR; s=[0]+[c['a']/30 for c in C]+[D]; DROP=4.27
def w(i,x): return s[i]+next(q[1] for q in C[i-1]['words'] if ''.join(z for z in q[0].lower() if z.isalnum())==x)
r=lambda x:np.sqrt((x**2).mean()); g=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i','{ROOT}/refs/aura/song.wav','-t','30','-ar','48000','-ac','2','-f','f32le','-']),'<f4').reshape(-1,2).astype(float); d0=s[11]+.03; m=np.zeros((N,2)); i=int((d0-DROP)*SR); k=min(N-i,len(g)); m[i:i+k]=g[:k]; ref=r(m[int(d0*SR):int((d0+3)*SR)]); im=s[14]
lp_=sosfiltfilt(butter(3,500/(SR/2),output='sos'),m,axis=0); mixw=np.interp(t,[0,im-.62,im-.25,im,s[15]-.01,s[15]],[0,0,1,1,1,0])[:,None]; m=m*(1-mixw)+lp_*1.1*mixw
m*=db(np.interp(t,[0,d0-DROP,d0-DROP+.6,d0-.02,d0,s[12]-.05,s[12]+.05,s[13]-.15,s[13],im-.3,im-.06,im,s[15]-.03,s[15],s[17]-.5,s[17]+.15,D],[-60,-14,-3,0,0,0,-7,-7,0,-2,-30,-60,-60,1,-2,-60,-60]))[:,None]
bed=X2.music(D+2,.82,True)[:N]; bed*=ref/r(bed)*db(np.interp(t,[0,s[4],s[4]+.5,s[5],s[8],D],[-17,-14,-60,-60,-60,-60]))[:,None]
def voice(q,g_,lo,ch):
    y=np.load(J+f'sound/voice_{q}.npy')[:N]; v=np.zeros((N,2)); v[:len(y)]=y[:,None]; v=hp(v,lo); sf.write(J+'work/v0.wav',v,SR,subtype='FLOAT'); subprocess.run(['ffmpeg','-v','error','-y','-i',J+'work/v0.wav','-af',ch+'acompressor=threshold=-26dB:ratio=4:attack=4:release=90:makeup=1','-c:a','pcm_f32le',J+'work/v1.wav'],check=True); v=sf.read(J+'work/v1.wav')[0]; return v*ref*db(g_)/r(v[np.abs(v).max(1)>.02])
n=verb(voice('n',-1.0,75,'equalizer=f=170:t=q:w=1:g=2,equalizer=f=320:t=q:w=1.2:g=-2,equalizer=f=3400:t=q:w=1:g=2.5,'),.5,.06,400,6000); c=voice('c',2.5,45,'equalizer=f=90:t=q:w=1:g=5,asoftclip=type=tanh:threshold=.5,'); c=verb(c,1.6,.5,200,4000); z=verb(voice('z',0,55,'equalizer=f=120:t=q:w=1:g=4,equalizer=f=4200:t=q:w=1:g=3,'),1.2,.22,300,7000); v=n+c+z
H,B,_,_,f,_=M.tools([],D,N)
B('night',0,s[4],-33,fi=.05); [H('breath',s[1]+.3+1.55*q,-20,0,1.2,rate=.62,fo=.4) for q in range(3)]; H('bark',w(2,'dogs')+.05,-27,0,.35,rate=1.25); H('hiss',w(2,'dogs')+.55,-26,0,.5,fo=.2); B('wind',s[3],s[4],-33); H('pop',w(3,'moon'),-18,rate=.8)
H('whoosh',s[4]+.50,-10,rate=.6); H('thud',s[4]+.62,-2); H('deep',s[4]+.62,-3); H('rumble' if False else 'dirt',s[4]+.66,-9,0,1.2,fo=.5); H('cgasp',s[4]+.9,-15,0,.9)
B('ring',s[5]+.02,s[8]+.10,-9,fi=.01,fo=.03); [H('bell',s[5]+.05+.11*q,-12,0,.25,rate=1.5+.1*(q%2)) for q in range(int((s[8]-s[5])/.11))]; H('deep',s[5],-5); H('cscream',s[6]+.15,-17,0,1.5,fo=.5); H('glitch',s[6]+.25,-16); H('crack',s[6]+.25,-7,rate=1.4); H('box',s[6]+.28,-12,0,.8)
H('whoosh',w(8,'took'),-11,rate=.8); H('cloth',w(8,'took'),-9,0,.6); H('thud',w(8,'took')+.25,-9); B('heart',s[9],s[10]+.5,-13,fi=.05); H('deep',s[10]+.55,-5); H('on',s[10]+.55,-11); B('buzz',s[10]+.55,s[11],-25,fi=.02)
H('deep',s[11]+.03,-1); H('thunder2',s[11]+.03,-5,0,2.6,fo=1.0); H('crack',s[11]+.05,-7); H('stone',s[11]+.3,-15,0,1.8,fo=.6); B('fire',s[11],s[14],-25,fi=.1,fo=.05); H('whoosh',s[13]+.1,-12,rate=.7); H('mclick',s[14]-.02,-3); H('click',s[14]-.01,-5)
H('deep',s[15]-.02,2); H('rboom',s[15]-.02,0,0,2.8,fo=1.2); H('thunder',s[15],-4,0,2.4,fo=1.0); H('whoosh',s[15]+.15,-6,rate=.6); H('thunder',s[16]+.62,-9,0,1.6,rate=1.2,fo=.8); H('thud',s[16]+.62,-4); H('whoosh',s[16]+.58,-12)
B('night',s[17]-.2,D,-31,fi=.3); H('breath',s[17]+.6,-19,0,1.2,rate=.62,fo=.4); H('breath',s[18]+.5,-19,0,1.1,rate=.62,fo=.4); [H('tick',s[18]+.2+.5*q,-22,0,.25) for q in range(3)]; H('ring',D-.16,-12,0,.16,fo=.01)
f=hp(np.asarray(f,float),30)*ref/db(-12); act=np.zeros(N)
for cc,a in zip(C,s[1:]):
    for q in cc['words']: act[max(0,int((a+q[1]-.05)*SR)):int((a+q[1]+q[2]+.10)*SR)]=1
h=int(.04*SR); act=np.convolve(np.pad(act,(h,h),'edge'),np.hanning(h)/np.hanning(h).sum(),'same')[h:h+N][:,None]; f*=1-.62*act; m*=1-.35*act; mix=hp(m+bed+f+v,28); e=int(.004*SR); mix[-e:]*=np.linspace(1,0,e)[:,None]
pre=R/'analysis/zd_pre2.wav'; out=R/'assets/zd_mix2.wav'; sf.write(pre,mix,SR,subtype='FLOAT'); G=-11-M.meas(pre)[0]
for _ in range(6):
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(pre),'-af',f'volume={G:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=2:release=60:level=false,aresample=48000','-c:a','pcm_s24le',str(out)],check=True); I,Q=M.meas(out)
    if abs(I+11)<.2: break
    G+=-11-I
A=np.abs(v).max(1)>.02; print('zd LUFS/TP',I,Q,'dur',round(D,2),'drop',round(d0,2),'hit',round(s[15],2),'voice-music %.1f voice-fx %.1f'%(DB(r(v[A]))-DB(r((m+bed)[A])),DB(r(v[A]))-DB(r(f[A]))))
if (R/'renders/zd_v.mp4').exists(): subprocess.run(['ffmpeg','-v','error','-y','-i',str(R/'renders/zd_v.mp4'),'-i',str(out),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac_mf','-b:a','320k','-shortest','-movflags','+faststart',str(R/'renders/zd_m.mp4')],check=True); print('final',M.meas(R/'renders/zd_m.mp4'))
for nm,x in(('voice',v),('music',m+bed),('fx',f),('mix',sf.read(out)[0])): print('%6s'%nm,' '.join('%4d'%DB(np.sqrt((x[z*SR:(z+1)*SR]**2).mean())) for z in range(int(D))))
