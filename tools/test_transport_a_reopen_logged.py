import ctypes as C, struct, time, datetime, json, pathlib
from ctypes import wintypes as W
k=C.WinDLL('kernel32',use_last_error=True)
class PE(C.Structure):
 _fields_=[('size',W.DWORD),('cnt',W.DWORD),('pid',W.DWORD),('heap',C.c_size_t),('mod',W.DWORD),('threads',W.DWORD),('ppid',W.DWORD),('pri',W.LONG),('flags',W.DWORD),('exe',W.WCHAR*260)]
class MOD(C.Structure):
 _fields_=[('size',W.DWORD),('mid',W.DWORD),('pid',W.DWORD),('g',W.DWORD),('p',W.DWORD),('base',C.POINTER(W.BYTE)),('len',W.DWORD),('h',W.HMODULE),('name',W.WCHAR*256),('path',W.WCHAR*260)]
class MBI(C.Structure):
 _fields_=[('BaseAddress',C.c_void_p),('AllocationBase',C.c_void_p),('AllocationProtect',W.DWORD),('PartitionId',W.WORD),('RegionSize',C.c_size_t),('State',W.DWORD),('Protect',W.DWORD),('Type',W.DWORD)]
k.CreateToolhelp32Snapshot.argtypes=[W.DWORD,W.DWORD];k.CreateToolhelp32Snapshot.restype=W.HANDLE
k.Process32FirstW.argtypes=k.Process32NextW.argtypes=[W.HANDLE,C.POINTER(PE)]
k.Module32FirstW.argtypes=k.Module32NextW.argtypes=[W.HANDLE,C.POINTER(MOD)]
k.CloseHandle.argtypes=[W.HANDLE]
k.OpenProcess.argtypes=[W.DWORD,W.BOOL,W.DWORD];k.OpenProcess.restype=W.HANDLE
k.ReadProcessMemory.argtypes=k.WriteProcessMemory.argtypes=[W.HANDLE,C.c_void_p,C.c_void_p,C.c_size_t,C.POINTER(C.c_size_t)]
k.VirtualQueryEx.argtypes=[W.HANDLE,C.c_void_p,C.POINTER(MBI),C.c_size_t];k.VirtualQueryEx.restype=C.c_size_t
def fail(): raise C.WinError(C.get_last_error())
s=k.CreateToolhelp32Snapshot(2,0);p=PE();p.size=C.sizeof(p);found=[]
ok=k.Process32FirstW(s,C.byref(p))
while ok:
 if p.exe.lower()=='san14ce_sc.exe':found.append(p.pid)
 ok=k.Process32NextW(s,C.byref(p))
k.CloseHandle(s)
if found!=[31236]:raise RuntimeError('Unexpected process; no write')
s=k.CreateToolhelp32Snapshot(0x18,31236);m=MOD();m.size=C.sizeof(m);mods=[]
ok=k.Module32FirstW(s,C.byref(m))
while ok:
 if m.name.lower()=='san14ce_sc.exe':mods.append((C.cast(m.base,C.c_void_p).value,m.len,m.path))
 ok=k.Module32NextW(s,C.byref(m))
k.CloseHandle(s)
if len(mods)!=1:raise RuntimeError('Unexpected module')
base,size,path=mods[0]
if base!=0x7ff6004f0000 or size<=0x1a4c750 or not path.lower().endswith('san14ce_sc.exe'):raise RuntimeError('Unexpected module identity')
h=k.OpenProcess(0x438,False,31236)
if not h:fail()
addr=base+0x1a4c05c
def read(a):
 b=C.create_string_buffer(4);n=C.c_size_t()
 if not k.ReadProcessMemory(h,a,b,4,C.byref(n)) or n.value!=4:fail()
 return b.raw
def write(b):
 n=C.c_size_t()
 if not k.WriteProcessMemory(h,addr,b,4,C.byref(n)) or n.value!=4:fail()
q=MBI()
if not k.VirtualQueryEx(h,addr,C.byref(q),C.sizeof(q)):fail()
old=read(addr);new=struct.pack('<I',100); baddr=base+0x1a4c74c
if read(baddr)!=struct.pack('<I',133):raise RuntimeError('Unexpected B; no write')
print('PRE',hex(addr),old.hex(),hex(q.Protect),path,flush=True)
if old!=struct.pack('<I',133) or (q.Protect,q.Type,q.State)!=(4,0x1000000,0x1000) or q.AllocationBase!=base:raise RuntimeError('Unexpected value or page; no write')
log=pathlib.Path('SAN14_camera_work/transport_a_reopen_samples.jsonl').open('x',encoding='utf-8',buffering=1)
def record(event):
 a=read(addr); b=read(baddr)
 log.write(json.dumps(dict(time=datetime.datetime.now().astimezone().isoformat(timespec='milliseconds'),event=event,A=struct.unpack('<I',a)[0],B=struct.unpack('<I',b)[0]))+'\n')
 return a,b
try:
 write(new)
 a,b=record('ACTIVE')
 print('ACTIVE',a.hex(),'B',b.hex(),time.strftime('%H:%M:%S'),flush=True)
 deadline=time.monotonic()+85
 while time.monotonic()<deadline:
  a,b=record('SAMPLE')
  if a!=new or b!=struct.pack('<I',133):raise RuntimeError('Unexpected value; stop')
  time.sleep(min(.5,max(0,deadline-time.monotonic())))
 record('END_WINDOW')
finally:
 b=read(addr)
 if b==new:write(old)
 elif b!=old:raise RuntimeError('Unexpected A; refusing overwrite')
 a,b=record('RESTORED')
 print('RESTORED',a.hex(),'B',b.hex(),time.strftime('%H:%M:%S'),flush=True)
 log.close()
 k.CloseHandle(h)
