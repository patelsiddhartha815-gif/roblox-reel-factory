"""DJ reel: the song runs through the same clock as the picture (tmap.tau): it stops with a tape stop, hangs in silence, is scratched back and forth, goes on; real recordings on top; ends on the hit with a ring-out"""
import json,subprocess,sys,numpy as np,soundfile as sf
sys.path.insert(0,'{ROOT}/ae-mcp/block-reels/dj'); from tmap import tau,strokes,B,S0,END
from sfx3112 import *
M.N_.update(hiss=485952,sneeze3=877399,wind=159509,crowd=637466,crickets=436528)
from mixd import verb,bp,hp,db,DB
from scipy.signal import butter,sosfiltfilt
J='{ROOT}/ae-mcp/block-reels/dj/'; C=json.load(open(J+'work/cuts.json')); DR=json.load(open(J+'work/t0.json'))['T0']; D=C[-1]['b']/30; N=int(D*SR); t=np.arange(N)/SR; r_=(t-DR)/B; A0=S0-DR-1
sg=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-ss',str(A0),'-t',str(D+4),'-i','{ROOT}/refs/DhmDzSKxeLu/song/yE-YfYVqtqs.wav','-ar','48000','-ac','2','-f','f32le','-']),'<f4').reshape(-1,2).astype(float); ax=np.arange(len(sg))/SR
at=lambda b:np.stack([np.interp(S0+b*B-A0,ax,sg[:,q]) for q in(0,1)],1)
T=lambda r:DR+r*B; rms=lambda x:np.sqrt((x**2).mean()); m=at(tau(r_)); g=np.ones(N)
u=(r_>=8.0)&(r_<12); x=np.clip((r_-8.35)/1.15,0,1); st=8+np.minimum(r_-8,.35)+1.15*(x-.5*x**2); m[u]=at(st[u]); g[u]=((1-x[u])**1.1)*(r_[u]<9.5)          # tape stop after the kick of beat 8
g*=1-np.clip((r_-11.97)/.02,0,1)*(r_<12); sc=(r_>=14)&(r_<18); v=np.abs(np.gradient(tau(r_))*SR*B); g[sc]*=np.clip(v[sc]/.7,0,1)*1.0
def fade(a,b_,c,d): return np.interp(r_,[a,b_,c,d],[0,1,1,0])
for j in(12,14,18): k=np.abs(r_-j)*B; g*=np.where((k<.006),k/.006,1)            # no clicks where the clock jumps
end=T(END); m*=g[:,None]; hold=np.clip((end+.17-t)/.05,0,1)[:,None]; m=m*hold; m=np.where((t>end-1)[:,None],verb(m,1.7,.60),m)
mref=rms(m[int(T(0)*SR):int(T(6)*SR)]); lo=sosfiltfilt(butter(3,700/(SR/2),output='sos'),m,axis=0); q=np.clip((t-(DR-.9))/.75,0,1)[:,None]; m=np.where((t<DR)[:,None],(lo*2.4*(1-q)+m*1.1*q)*db(-1),m); dip=np.interp(r_,[23,24,31.6,31.9,31.97,32],[1,1.35,1.5,1.5,.0,1]); m*=dip[:,None]
v=np.zeros((N,2)); y=sf.read(J+'sound/sam48.wav')[0]; n=min(len(y),N); v[:n]=y[:n,None]; v=hp(v,75); a_=J+'work/v0.wav'; sf.write(a_,v,SR,subtype='FLOAT'); subprocess.run(['ffmpeg','-v','error','-y','-i',a_,'-af','equalizer=f=170:t=q:w=1:g=2,equalizer=f=320:t=q:w=1.2:g=-2,equalizer=f=3400:t=q:w=1:g=2.5,acompressor=threshold=-26dB:ratio=4:attack=4:release=90:makeup=1','-c:a','pcm_f32le',J+'work/v1.wav'],check=True); v=sf.read(J+'work/v1.wav')[0]; k=np.abs(v).max(1)>.02; v*=mref*1.05/rms(v[k])
m*=db(np.interp(t,[0,DR-.12,DR],[-4,-4,0]))[:,None]
H,Bd,_,_,fx,_=M.tools([],D,N)
H('crowd',.0,-25,0,3.0,fo=.6); H('yay',T(.2),-22,0,2.6,fo=1.0); H('deep',T(0),-9); H('whoosh',T(-.35),-17)
H('off',T(8)+.02,-9); H('cgasp',T(8.7),-19,0,.8); Bd('crickets',T(9.3),T(11.9),-27,fi=.15); H('pop',T(10),-20,rate=1.3); H('thud',T(12)+.09,-5); H('deep',T(12)+.05,-8); H('on',T(11.93),-12)
H('hum',T(22.4),-60); H('breath',T(24.3),-17,0,.9); H('breath',T(26.2),-15,0,1.0,rate=1.12); H('breath',T(30.5),-11,0,.75,rate=.9); H('rise',T(30.2),-26,0,.7)
H('sneeze',T(32)-.05,-3); H('deep',T(32),-7); H('sneezew',T(33.5)+.02,-8); H('sneeze2',T(33.5)+.10,-9,rate=1.2); H('sneeze3',T(33.5)+.06,-10); H('whoosh',T(33.9),-12); [H('thud',T(33.5)+.62+.06*i,-11-i,rate=1+.08*i) for i in range(4)]
H('cloth',T(38),-14,0,.4); H('off',T(38)+.10,-12); H('bell',T(39),-19,0,.7,rate=1.6,fo=.4); H('yay',T(40.1),-18,0,3.0,fo=.8); H('deep',end,-6); H('clap',end+.10,-18,0,.9)
fx=hp(np.asarray(fx,float),40)*mref/db(-15); mix=hp(m+v+fx,32); x=int(.02*SR); mix[-x:]*=np.linspace(1,0,x)[:,None]
pre=R/'analysis/dj_pre2.wav'; out=R/'assets/dj_mix2.wav'; sf.write(pre,mix,SR,subtype='FLOAT'); G=-11-M.meas(pre)[0]
for _ in range(6):
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(pre),'-af',f'volume={G:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=2:release=60:level=false,aresample=48000','-c:a','pcm_s24le',str(out)],check=True); I,P=M.meas(out)
    if abs(I+11)<.2: break
    G+=-11-I
print('dj LUFS/TP',I,P,'dur',round(D,2),'drop',round(DR,2),'end hit',round(end,2),'voice-music %.1f'%(DB(rms(v[k]))-DB(rms(m[k]))))
if (R/'renders/dj_v.mp4').exists() and 'audio' not in sys.argv: subprocess.run(['ffmpeg','-v','error','-y','-i',str(R/'renders/dj_v.mp4'),'-i',str(out),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac_mf','-b:a','320k','-shortest','-movflags','+faststart',str(R/'renders/dj_m.mp4')],check=True); print('final',M.meas(R/'renders/dj_m.mp4'))
for nm,x in(('voice',v),('music',m),('fx',fx),('mix',sf.read(out)[0])): print('%6s'%nm,' '.join('%4d'%DB(np.sqrt((x[int(z*SR*B*2):int((z+1)*SR*B*2)]**2).mean())) for z in range(int(D/B/2))))
