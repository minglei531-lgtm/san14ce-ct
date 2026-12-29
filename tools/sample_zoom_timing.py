import ctypes as C, struct, sys
from ctypes import wintypes as W
k=C.WinDLL('kernel32',use_last_error=True)
class PE32(C.Structure):
 _fields_=[('size',W.DWORD),('cnt',W.DWORD),('pid',W.DWORD),('heap',C.c_size_t),('mod',W.DWORD),('threads',W.DWORD),('ppid',W.DWORD),('pri',W.LONG),('flags',W.DWORD),('exe',W.WCHAR*260)]
class MOD(C.Structure):
 _fields_=[('size',W.DWORD),('mid',W.DWORD),('pid',W.DWORD),('g',W.DWORD),('p',W.DWORD),('base',C.POINTER(W.BYTE)),('len',W.DWORD),('h',W.HMODULE),('name',W.WCHAR*256),('path',W.WCHAR*260)]
k.CreateToolhelp32Snapshot.argtypes=[W.DWORD,W.DWORD];k.CreateToolhelp32Snapshot.restype=W.HANDLE
k.Process32FirstW.argtypes=k.Process32NextW.argtypes=[W.HANDLE,C.POINTER(PE32)]
k.Module32FirstW.argtypes=k.Module32NextW.argtypes=[W.HANDLE,C.POINTER(MOD)]
k.CloseHandle.argtypes=[W.HANDLE]
k.OpenProcess.argtypes=[W.DWORD,W.BOOL,W.DWORD];k.OpenProcess.restype=W.HANDLE
k.ReadProcessMemory.argtypes=[W.HANDLE,C.c_void_p,C.c_void_p,C.c_size_t,C.POINTER(C.c_size_t)]
def fail(): raise C.WinError(C.get_last_error())
s=k.CreateToolhelp32Snapshot(2,0);p=PE32();p.size=C.sizeof(p); found=[]
ok=k.Process32FirstW(s,C.byref(p))
while ok:
 if p.exe.lower()=='san14ce_sc.exe':found.append(p.pid)
 ok=k.Process32NextW(s,C.byref(p))
k.CloseHandle(s)
if len(found)!=1: raise RuntimeError(f'Expected one game, got {len(found)}')
pid=found[0];s=k.CreateToolhelp32Snapshot(0x18,pid);m=MOD();m.size=C.sizeof(m);ok=k.Module32FirstW(s,C.byref(m)); mods=[]
while ok:
 if m.name.lower()=='san14ce_sc.exe':mods.append((C.cast(m.base,C.c_void_p).value,m.len))
 ok=k.Module32NextW(s,C.byref(m))
k.CloseHandle(s)
if len(mods)!=1:raise RuntimeError('Module not unique')
base,size=mods[0];h=k.OpenProcess(0x410,False,pid)
if not h:fail()
def read(addr,n):
 buf=C.create_string_buffer(n);got=C.c_size_t()
 if not k.ReadProcessMemory(h,addr,buf,n,C.byref(got)):return None
 return buf.raw[:got.value]


class MBI(C.Structure):
 _fields_=[('BaseAddress',C.c_void_p),('AllocationBase',C.c_void_p),('AllocationProtect',W.DWORD),('PartitionId',W.WORD),('RegionSize',C.c_size_t),('State',W.DWORD),('Protect',W.DWORD),('Type',W.DWORD)]
k.VirtualQueryEx.argtypes=[W.HANDLE,C.c_void_p,C.POINTER(MBI),C.c_size_t]
k.VirtualQueryEx.restype=C.c_size_t


import time,csv
r=0x1b67304;end=0x1b6793c
k.CloseHandle(h)
h=k.OpenProcess(0x410,False,pid)
if not h:fail()
k.VirtualQueryEx.argtypes=[W.HANDLE,C.c_void_p,C.POINTER(MBI),C.c_size_t]
pos=base+r
while pos<base+end:
 q=MBI()
 if not k.VirtualQueryEx(h,pos,C.byref(q),C.sizeof(q)):fail()
 if q.State!=0x1000 or q.Protect not in (2,4,8,0x20,0x40,0x80):raise RuntimeError('Range not readable')
 nxt=(q.BaseAddress or 0)+q.RegionSize
 if nxt<=pos:raise RuntimeError('Invalid region')
 pos=nxt
print('PID',pid,'base',hex(base),'range readable; start in 4s',flush=True)
time.sleep(4)
offsets=[0,0x330,0x5dc,0x634]
out='SAN14_camera_work/缩放只读时序.csv'
start=time.perf_counter();last=None;samples=0;miss=0
try:
 with open(out,'w',newline='',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(['elapsed_ms','1B67304','1B67634','1B678E0','1B67938'])
  while time.perf_counter()-start<28:
   b=read(base+r,end-r)
   if b is None or len(b)!=end-r:miss+=1;break
   v=tuple(struct.unpack_from('<I',b,i)[0] for i in offsets)
   samples+=1
   if v!=last:
    ms=round((time.perf_counter()-start)*1000,3)
    w.writerow([ms,*v]);f.flush();print(ms,v,flush=True);last=v
   time.sleep(.005)
finally:
 k.CloseHandle(h)
 print('END samples',samples,'read_failures',miss,flush=True)
