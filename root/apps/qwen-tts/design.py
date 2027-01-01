"""env/Scripts/python -X utf8 design.py [names]: designed (invented, no real person) narrator voices read the ek opening -> samples/<name>_<take>.wav"""
import os,sys; os.environ.update(HF_HOME='{ROOT}/apps/qwen-tts/hf',HF_HUB_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1')
import torch,soundfile as sf,time,gc
from qwen_tts import Qwen3TTSModel
T="""On our street, when the power goes out, somebody new is in your house when it comes back. And you remember them... like they've always been there. So every door has a number. The Parkers, four. Us, five. The second the lights come back, you count. One too many? You send them out, before the next blackout. Because if you don't... somebody REAL disappears.
Mister Harris counts his family three times a day. He counts the goat! My friend Benny has two grandmas. They both bake. He never told anyone.
I'm Sam. And last night, right in the middle of dinner... the lights went out."""
V={
'A_sam':"Male American voice, about nineteen, telling a scary secret to his best friend late at night. Close to the microphone, breathy and intimate, a little out of breath, quick and nervous. Big natural pitch swings: he rushes the exciting parts, drops almost to a whisper on the creepy parts, and sounds dryly amused on the funny lines.",
'B_deep':"Deep, gravelly male American movie-trailer narrator in his forties. Slow burn horror storyteller, rich low chest voice, dramatic pauses, menacing emphasis on key words, sly dark humor on the funny lines, quiet and dangerous at the end.",
'C_girl':"Young adult American woman in her twenties, true crime podcast storyteller. Expressive, playful and conspiratorial, like gossip that turns scary. Lively melody, strong emphasis, sudden hushed tone on the creepy lines, a little laugh in the voice on the funny lines.",
'D_hype':"Energetic male American YouTube storyteller in his mid twenties. Fast, punchy, wide-eyed, extremely expressive with big rises and falls in pitch, amazed and alarmed, stresses the shocking words hard, then suddenly quiet and tense for the scary lines."}
m=Qwen3TTSModel.from_pretrained('{ROOT}/apps/qwen-tts/hf/hub/models--Qwen--Qwen3-TTS-12Hz-1.7B-VoiceDesign/snapshots/5ecdb67327fd37bb2e042aab12ff7391903235d3',device_map='cuda:0',dtype=torch.bfloat16,attn_implementation='sdpa')
print('loaded',round(torch.cuda.memory_allocated()/1e9,2),'GB',flush=True)
names=sys.argv[1:] or list(V)
for k in range(2):
    todo=[n for n in names if not os.path.exists(f'samples/{n}_{k}.wav')]
    if not todo: continue
    torch.manual_seed(40+k); t=time.time(); print('take',k,todo,flush=True)
    w,sr=m.generate_voice_design(text=[T.replace('\n',' ')]*len(todo),language=['English']*len(todo),instruct=[V[n] for n in todo],max_new_tokens=850)
    for n,y in zip(todo,w): sf.write(f'samples/{n}_{k}.wav',y,sr); print(n,k,round(len(y)/sr,1),'s audio in',flush=True)
    print('took',round(time.time()-t),'s, peak',round(torch.cuda.max_memory_allocated()/1e9,2),'GB',flush=True); gc.collect(); torch.cuda.empty_cache(); time.sleep(30)
print('DESIGN END')
