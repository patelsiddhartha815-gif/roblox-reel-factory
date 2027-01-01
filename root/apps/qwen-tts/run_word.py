"""30 Dec: one clear 'Run.': said at the end of a sentence, cut out by its word times, tested alone with whisper (a single word alone comes out as mumbling)"""
import os,sys; os.environ['HF_HOME']=os.environ['TORCH_HOME']='{ROOT}/apps/voice-local/hf'
sys.path.append('{ROOT}/tools'); import fullspeed; fullspeed.on()
import torch,soundfile as sf,numpy as np; from chatterbox.tts import ChatterboxTTS
m=ChatterboxTTS.from_pretrained(device='cuda'); O='sam/wd_man2'; os.makedirs(O,exist_ok=True); n=0
for t,ex,ref in (("Listen to me. You have to run. Run!",.7,'cb/ref_tense.wav'),("Get up, and run. Run!",.6,'cb/ref_tense.wav'),("Do not look back. Just run!",.7,'cb/ref_tense.wav'),("There is only one thing to do now. Run!",.65,'cb/ref_open.wav')):
    m.prepare_conditionals(ref,exaggeration=ex)
    for k in range(3):
        torch.manual_seed(900+n); w=m.generate(t,exaggeration=ex,cfg_weight=.4,temperature=.7).cpu().numpy()[0]; sf.write(f'{O}/{n}.wav',w,m.sr); open(f'{O}/{n}.txt','w').write(t); print(n,round(len(w)/m.sr,2),flush=True); n+=1
del m; torch.cuda.empty_cache()
sys.path.insert(0,'.'); from alignlib import align; from faster_whisper import WhisperModel
W=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=4)
for i in range(n):
    y,sr=sf.read(f'{O}/{i}.wav'); T=open(f'{O}/{i}.txt').read().split(); w=align(y,sr,T); a,b,c=w[-1]; a=max(w[-2][1]+.01,a-.06); z=y[int(a*sr):int(min(len(y)/sr,b+.22)*sr)].copy(); f=int(.008*sr); z[:f]*=np.linspace(0,1,f); z[-f*4:]*=np.linspace(1,0,f*4); q=f'{O}/run_{i}.wav'; sf.write(q,z,sr)
    s=[x.text for x in W.transcribe(q,beam_size=5)[0]]; p=[x.text for x in W.transcribe(f'{O}/{i}.wav')[0]]; print(i,round(c,2),round(len(z)/sr,2),'word:',s,'| whole:',p,flush=True)
print('RUNWORD END')
