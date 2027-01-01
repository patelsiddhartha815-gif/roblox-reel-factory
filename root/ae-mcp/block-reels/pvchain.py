"""pvchain.py <reel[:shot,shot]> ..: waits for a running preview, then tm.py + preview of each reel, one after another (detached)"""
import sys,time,subprocess,os; B='{ROOT}/ae-mcp/block-reels/'; V='{ROOT}/apps/voice-local/env/Scripts/python.exe'; bash=r'C:\Program Files\Git\bin\bash.exe'; w,*R=sys.argv[1:]
while w!='-' and 'PV2 END' not in open(B+w+'/work/pv.txt').read(): time.sleep(2)
for r in R:
    d,_,s=r.partition(':'); open(B+d+'/work/pv.txt','w').close(); subprocess.run([V,'-X','utf8','tm.py'],cwd=B+d,stdout=open(B+d+'/work/tm.log','w'),stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL); subprocess.run([bash,'pv2.sh',d]+[q for q in s.split(',') if q],cwd=B,stdout=open(B+d+'/work/pv.txt','a'),stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,creationflags=0x08000000)
