"""retry.py <reel>: like rn.cmd, but when Blender dies (graphics card reset, memory full) it waits for 2 GB free memory and goes on with the missing frames, up to 8 times"""
import sys,os,subprocess,time,json,ctypes; d=sys.argv[1]; os.chdir(f'{ROOT}/ae-mcp/block-reels/{d}'); n=json.load(open('work/cuts.json'))[-1]['b']
class M(ctypes.Structure): _fields_=[('l',ctypes.c_ulong),('p',ctypes.c_ulong)]+[(x,ctypes.c_ulonglong) for x in('t','a','b','c','e','f','g')]
def free(): m=M(); m.l=ctypes.sizeof(m); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.a/2**30
have=lambda:sum(os.path.exists(f'work/frames/{f:05}.png') for f in range(1,n+1)); lg=open('work/retry.log','a')
for k in range(8):
    if have()<n:
        t=time.time()
        while free()<2 and time.time()-t<900: time.sleep(5)
        lg.write(f'{time.strftime("%H:%M:%S")} try {k+1}, {have()}/{n} frames, {free():.1f} GB free\n'); lg.flush(); subprocess.run([sys.executable,'-c',"import sys;sys.path[:0]=['.','{ROOT}/tools'];import fullspeed;fullspeed.on();import run;run.render(1)"],stdout=open('work/render_try.log','a'),stderr=subprocess.STDOUT); time.sleep(8)
    if have()==n: break
else: lg.write('GAVE UP\n')
if have()==n: subprocess.run([sys.executable,'lib/finish.py'],stdout=open('work/render_try.log','a'),stderr=subprocess.STDOUT)
open('work/render.log','a').write('RENDER END\n'); lg.write(time.strftime('%H:%M:%S')+' done\n')
