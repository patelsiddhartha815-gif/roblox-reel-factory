"""python chain.py <wait_for> <reel> ...: waits till the first reel's render log says RENDER END, then renders the others one after another"""
import sys,time,subprocess; w,*R=sys.argv[1:]; L=lambda d:open(f'{ROOT}/ae-mcp/block-reels/{d}/work/render.log',encoding='utf-8',errors='replace').read()
while 'RENDER END' not in L(w): time.sleep(5)
for d in R: subprocess.run(['cmd','/c',r'{ROOT}\ae-mcp\block-reels\rn.cmd',d])
