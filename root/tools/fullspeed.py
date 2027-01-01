"""fullspeed.py <pid|image name>..: tells Windows not to run OUR background jobs in power saving mode (EcoQoS). Lasts until the job ends; no system setting is changed. on() does it for the calling process."""
import ctypes as C,sys,subprocess
class S(C.Structure): _fields_=[('v',C.c_ulong),('c',C.c_ulong),('s',C.c_ulong)]
k=C.WinDLL('kernel32',use_last_error=True); k.OpenProcess.restype=C.c_void_p; k.GetCurrentProcess.restype=C.c_void_p; k.SetProcessInformation.argtypes=[C.c_void_p,C.c_int,C.c_void_p,C.c_ulong]
def _set(h): x=S(1,1,0); return bool(k.SetProcessInformation(h,4,C.byref(x),C.sizeof(x)))
def on(): return _set(k.GetCurrentProcess())
if __name__=='__main__':
    for p in sys.argv[1:]: h=k.OpenProcess(0x0200|0x1000,0,int(p)); print(p,bool(h) and _set(h))
