"""python two_pass.py <takes> <id> ..   Sam's voice when the 6 GB card is half full (a game is open): pass 1 = words -> sound tokens (word model alone on the card), pass 2 = tokens -> wav (sound model alone).
Same seeds, reference and settings as sam.py gen. Lines for other people: EXTRA below (folder, line number, text, exaggeration, cfg, ref). Files that exist are kept."""
import sys,os,time,json; sys.path.append('{ROOT}/tools'); import fullspeed; fullspeed.on()
os.environ['HF_HOME']=os.environ['TORCH_HOME']='{ROOT}/apps/voice-local/hf'
import torch,torch.nn.functional as F,soundfile as sf; from chatterbox.tts import ChatterboxTTS,punc_norm,drop_invalid_tokens
N=int(sys.argv[1]); IDS=sys.argv[2:]; EXTRA=json.load(open('extra.json',encoding='utf-8')) if os.path.exists('extra.json') else []
_a=sys.argv; sys.argv=['sam.py','none']; src=open('sam.py',encoding='utf-8').read().split("if mode=='gen':")[0]; exec(src); sys.argv=_a
J=[(f'sam/{d}/{i}_{k}.wav',t,ex,cf,ref,70+10*k+i,.75) for d,i,t,ex,cf,ref,n in EXTRA for k in range(n)]+[(f'sam/{d}/p{i}_{k}.wav',t.replace('"','').replace('...',','),(STYLE.get(d) or [.72]*99)[i],.35 if k%2 else .4,'cb/ref_tense.wav',31+100*k+i,.8) for k in range(N) for d in IDS for i,t in enumerate(paras(d))]
J=[j for j in J if not os.path.exists(j[0])]; print(len(J),'clips',flush=True); m=ChatterboxTTS.from_pretrained(device='cpu'); print('loaded',flush=True); C={}
for r in {j[4] for j in J}: m.prepare_conditionals(r,exaggeration=.5); C[r]=(m.conds.t3,m.conds.gen)
m.t3.to('cuda'); T=[]; t0=time.time(); from chatterbox.models.t3.modules.cond_enc import T3Cond
with torch.inference_mode():
    for f,t,ex,cf,r,seed,tp in J:
        c=C[r][0]; c=T3Cond(speaker_emb=c.speaker_emb,cond_prompt_speech_tokens=c.cond_prompt_speech_tokens,emotion_adv=ex*torch.ones(1,1,1)).to(device='cuda'); torch.manual_seed(seed); x=m.tokenizer.text_to_tokens(punc_norm(t)).to('cuda'); x=torch.cat([x,x],0); x=F.pad(F.pad(x,(1,0),value=m.t3.hp.start_text_token),(0,1),value=m.t3.hp.stop_text_token)
        y=m.t3.inference(t3_cond=c,text_tokens=x,max_new_tokens=1000,temperature=tp,cfg_weight=cf,repetition_penalty=1.2,min_p=.05,top_p=1.0)[0]; y=drop_invalid_tokens(y); T.append(y[y<6561].cpu()); print('tokens',f,len(T[-1]),round(time.time()-t0),flush=True)
    m.t3.to('cpu'); torch.cuda.empty_cache(); m.s3gen.to('cuda'); mv=lambda d:{k:(v.to('cuda') if torch.is_tensor(v) else v) for k,v in d.items()}; G={r:mv(c[1]) for r,c in C.items()}
    for (f,*_,r,seed,tp),y in zip(J,T):
        w,_=m.s3gen.inference(speech_tokens=y.to('cuda'),ref_dict=G[r]); w=m.watermarker.apply_watermark(w.squeeze(0).cpu().numpy(),sample_rate=m.sr); os.makedirs(os.path.dirname(f),exist_ok=True); sf.write(f,w,m.sr); print('wav',f,round(len(w)/m.sr,1),'s at',round(time.time()-t0),flush=True)
print('VOICES END',flush=True)
