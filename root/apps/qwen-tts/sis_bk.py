"""sister's lines for bk: Chatterbox with our own designed girl voice (C_girl, no real person) as reference"""
import os,sys; os.environ['HF_HOME']=os.environ['TORCH_HOME']='{ROOT}/apps/voice-local/hf'
import torch,soundfile as sf,librosa; from chatterbox.tts import ChatterboxTTS
y,sr=sf.read('samples/C_girl_0.wav'); sf.write('sam/ref_girl.wav',y[:int(12*sr)],sr)
m=ChatterboxTTS.from_pretrained(device='cuda'); os.makedirs('sam/bk_sis',exist_ok=True)
for i,(t,ex,cf) in {2:("You're going to lose.",.6,.4),6:("I did.",.35,.5),8:("And... I'm not your sister.",.4,.45)}.items():
    for k in range(5):
        m.prepare_conditionals('sam/ref_girl.wav',exaggeration=ex); torch.manual_seed(70+10*k+i); w=m.generate(t,exaggeration=ex,cfg_weight=cf,temperature=.75).cpu().numpy()[0]; sf.write(f'sam/bk_sis/{i}_{k}.wav',w,m.sr); print(i,k,round(len(w)/m.sr,2),flush=True)
print('SIS END')
