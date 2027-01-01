"""dj, dadi2 (dg), zed (zd), alien (al), lightning (zl) with free-licence music in the same beat grid -> assets/<id>_wide.wav"""
import subprocess,sys,os,shutil,numpy as np,soundfile as sf,librosa
I='{ROOT}/refs/incompetech/'; A='assets/'; SR=48000
def sub(f,src,ratio,dst,L,o):
    """song second `src` lands on `dst`, tempo x ratio"""
    subprocess.run(['ffmpeg','-v','error','-y','-i',I+f,'-af',f'aresample=48000,rubberband=tempo={ratio:.6f}:pitchq=quality','-ac','2','-c:a','pcm_f32le','_s.wav'],check=True); y=sf.read('_s.wav')[0]; n=int(L*SR); z=np.zeros((n,2)); i=int((dst-src/ratio)*SR)
    if i>=0: k=min(n-i,len(y)); z[i:i+k]=y[:k]
    else: k=min(n,len(y)+i); z[:k]=y[-i:-i+k]
    sf.write(o,z,SR,subtype='PCM_16'); os.remove('_s.wav')
y,sr=librosa.load(I+'Volatile_Reaction.mp3',sr=11025,offset=24,duration=12); r=librosa.feature.rms(y=y,hop_length=128)[0]; k=np.argmax([r[i:i+60].mean()-r[max(0,i-60):i].mean() for i in range(60,len(r)-60)])+60; drop=24+k*128/sr; print('Volatile drop',round(drop,2))
J=[('dj','Spazzmatica Polka.mp3',.08+60/140*8,(60/140)/.44444,85.52,130,'{ROOT}/refs/DhmDzSKxeLu/song/yE-YfYVqtqs.wav'),('dg','Quirky Dog.mp3',.08+60/118*48,(60/118)/.484,71.93,140,'{ROOT}/refs/DhjwaHaNNUE/song/1h1aA9lYCaM.wav'),('zd','Volatile_Reaction.mp3',drop,1.0,4.27,40,'{ROOT}/refs/aura/song.wav'),('al','Wholesome.mp3',.34,1.0,0,40,'{ROOT}/refs/never/song.wav'),('zl','Wholesome.mp3',.34+60/128*32,1.0,0,40,'{ROOT}/refs/never/song.wav')]
for k,f,src,ra,dst,L,old in J:
    w=f'{HOME}/block-work/free_{k}.wav'; sub(f,src,ra,dst,L,w); c=open(f'mix_{k}.py',encoding='utf-8').read(); assert old in c; c=c.replace(old,w).replace("if (R/'renders/","if False and (R/'renders/").replace("if (R/f'renders/","if False and (R/f'renders/")
    had=os.path.exists(f'{A}{k}_mix2.wav'); had and shutil.copyfile(f'{A}{k}_mix2.wav',f'{A}{k}_keep.wav'); open('_mw.py','w',encoding='utf-8').write(c); r=subprocess.run([sys.executable,'-X','utf8','_mw.py'],capture_output=True,text=True,encoding='utf-8'); print(k,f,r.stdout[:130].replace('\n',' '),r.stderr[-200:] if r.returncode else '',flush=True)
    if r.returncode==0: shutil.move(f'{A}{k}_mix2.wav',f'{A}{k}_wide.wav')
    had and shutil.move(f'{A}{k}_keep.wav',f'{A}{k}_mix2.wav')
os.path.exists('_mw.py') and os.remove('_mw.py'); print('WM2END')
