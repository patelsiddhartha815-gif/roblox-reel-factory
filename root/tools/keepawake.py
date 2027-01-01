"""keepawake.py "YYYY-MM-DD HH:MM": stop the PC from sleeping until then (no system setting is changed; ends with this process)"""
import ctypes,sys,time,datetime as d
end=d.datetime.strptime(sys.argv[1],'%Y-%m-%d %H:%M')
while d.datetime.now()<end: ctypes.windll.kernel32.SetThreadExecutionState(0x80000000|0x1|0x40); time.sleep(50)
ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
