"""rn.cmd <reel>: full render (1 Blender) then finish (captions), at full speed"""
import sys,os; sys.path[:0]=['.','{ROOT}/tools']; import fullspeed; fullspeed.on(); import run
run.render(1); run.py('finish.py'); print('FINISHED')
