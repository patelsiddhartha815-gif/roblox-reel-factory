"""voice-local env: Chatterbox clone of voice A for the episode chunks -> cb/<chunk>_<take>.wav (resumable)"""
import os,json,time; os.environ['HF_HOME']=os.environ['TORCH_HOME']='{ROOT}/apps/voice-local/hf'
import torch,soundfile as sf,re
from chatterbox.tts import ChatterboxTTS
C=json.load(open('ek/chunks.json')) if os.path.exists('ek/chunks.json') else {k:v for k,v in re.findall(r"^'(c\d+)':\"(.*?)\"[,}]",open('gen_ek.py',encoding='utf-8').read(),re.M)}
print(len(C),'chunks',flush=True); y,sr=sf.read('samples/A_sam_1.wav'); sf.write('cb/ref_open.wav',y[int(5.4*sr):int(17.35*sr)],sr); sf.write('cb/ref_tense.wav',y[int(29.9*sr):int(42*sr)],sr)
m=ChatterboxTTS.from_pretrained(device='cuda'); print('loaded',flush=True)
for k,(rf,ex,cfg) in enumerate([('tense',.75,.4),('open',.85,.35)]):
    m.prepare_conditionals(f'cb/ref_{rf}.wav',exaggeration=ex)
    for c,t in C.items():
        f=f'cb/{c}_{k}.wav'
        if os.path.exists(f): continue
        torch.manual_seed(7+k); a=time.time(); w=m.generate(t.replace('...',','),exaggeration=ex,cfg_weight=cfg,temperature=.8).cpu().numpy()[0]; sf.write(f,w,m.sr); print(c,k,round(len(w)/m.sr,1),'s in',round(time.time()-a),flush=True); time.sleep(3)
print('CB END')
