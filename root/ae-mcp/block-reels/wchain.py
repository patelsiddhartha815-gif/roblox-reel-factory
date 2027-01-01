"""wchain.py <step> <reel> ..: 16:9 pictures of finished stories -> {HOME}/block-work/wide/<reel>/00001.jpg; waits while another Blender or the voice uses the card; goes on after a crash"""
import sys,os,json,subprocess,time; B='{HOME}/Blender/blender-5.3.0-windows-x64/blender.exe'; W='{HOME}/block-work/wide'; st=int(sys.argv[1]); lg=open(W+'/chain.log','a')
def say(*a): lg.write(time.strftime('%H:%M:%S ')+' '.join(map(str,a))+'\n'); lg.flush()
def busy():
    o=subprocess.run(['powershell','-NoProfile','-c',"Get-CimInstance Win32_Process | ? {($_.Name -eq 'blender.exe') -or ($_.Name -eq 'python.exe' -and $_.CommandLine -match 'sam.py gen')} | % {$_.ProcessId}"],capture_output=True,text=True,creationflags=0x08000000).stdout.split(); return bool(o)
for d in sys.argv[2:]:
    C=json.load(open(f'{d}/work/cuts.json')); S={}
    for c in C: S.setdefault(c['set'],[]).append((c['a']+1+((c['a'])%st and st-(c['a']%st)),c['b']))
    o=f'{W}/{d}'; need=[f for v in S.values() for a,b in v for f in range(a,b+1,st)]
    for k in range(6):
        if all(os.path.exists(f'{o}/{f:05}.jpg') for f in need): break
        for s,v in S.items():
            if all(os.path.exists(f'{o}/{f:05}.jpg') for a,b in v for f in range(a,b+1,st)): continue
            while busy(): time.sleep(20)
            t=time.time(); r=subprocess.run([B,'-b','--gpu-backend','opengl','--factory-startup',f'{d}/work/{s}.blend','-P','wr.py','--',o,f'{d}:{s}','16',str(st),','.join(f'{a}-{b}' for a,b in v)],env={**os.environ,'SHIM_MCCOMPAT':'0x800000001'},stdout=open(f'{W}/last.txt','w'),stderr=subprocess.STDOUT); say(d,s,'rc',r.returncode,round(time.time()-t),'s')
    say(d,'pictures',sum(os.path.exists(f'{o}/{f:05}.jpg') for f in need),'of',len(need))
say('CHAIN END step',st)
