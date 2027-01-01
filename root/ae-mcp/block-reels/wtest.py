import json,subprocess,os,sys; B='{HOME}/Blender/blender-5.3.0-windows-x64/blender.exe'; O='{HOME}/block-work/wide/test'
for d in sys.argv[1:]:
    C=json.load(open(f'{d}/work/cuts.json')); S={}
    for c in C[::max(1,len(C)//3)][:3]: S.setdefault(c['set'],[]).append(c['a']+int((c['b']-c['a'])*.6))
    for k,v in S.items(): subprocess.run([B,'-b',f'{d}/work/{k}.blend','-P','wide.py','--',f'{O}/{d}','30','8',','.join(map(str,v))],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    print(d,'ok',flush=True)
print('WT END')
