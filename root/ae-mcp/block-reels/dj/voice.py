"""voice-local python voice.py: Sam's line -> sound/sam48.wav + sam.json (pause after 'town' shortened, a little faster)"""
import json,subprocess,numpy as np,soundfile as sf
Q='{ROOT}/apps/qwen-tts/'; p=json.load(open(Q+'sam/dj/picks.json'))['0']; y,sr=sf.read(Q+p['f']); w=p['w']; T=1.10; cut=(w[2][2]+.14,w[3][1]-.16); f=int(.008*sr)
a=y[int((w[0][1]-.06)*sr):int(cut[0]*sr)].copy(); b=y[int(cut[1]*sr):int((w[-1][2]+.20)*sr)].copy(); a[-f:]*=np.linspace(1,0,f); b[:f]*=np.linspace(0,1,f); b[-4*f:]*=np.linspace(1,0,4*f); z=np.r_[np.zeros(int(.03*sr)),a,b]; sf.write('sound/_t.wav',z,sr,subtype='FLOAT')
subprocess.run(['ffmpeg','-v','error','-y','-i','sound/_t.wav','-af',f'aresample=48000,rubberband=tempo={T}:pitchq=quality:transients=crisp','-c:a','pcm_f32le','sound/sam48.wav'],check=True)
g=cut[1]-cut[0]; o=w[0][1]-.06-.03; W=[[q[0],round((q[1]-o-(g if i>2 else 0))/T,3),round((q[2]-q[1])/T,3)] for i,q in enumerate(w)]; json.dump(W,open('sound/sam.json','w')); print(W,'wpm',round(60*len(W)/(W[-1][1]+W[-1][2]-W[0][1])))
