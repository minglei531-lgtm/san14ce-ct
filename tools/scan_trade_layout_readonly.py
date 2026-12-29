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



import datetime,json,time
from pathlib import Path
class MBI(C.Structure):
 _fields_=[('BaseAddress',C.c_void_p),('AllocationBase',C.c_void_p),('AllocationProtect',W.DWORD),('PartitionId',W.WORD),('RegionSize',C.c_size_t),('State',W.DWORD),('Protect',W.DWORD),('Type',W.DWORD)]
k.VirtualQueryEx.argtypes=[W.HANDLE,C.c_void_p,C.POINTER(MBI),C.c_size_t]
k.VirtualQueryEx.restype=C.c_size_t
known=[0x1a4c02c,0x1a4c05c,0x1a4c074,0x1a4c08c]
baseline=[int.from_bytes(read(base+r,4) or b'', 'little') for r in known]
regions=[]; cursor=0x10000; end=0x800000000000
while cursor<end:
 m=MBI()
 if not k.VirtualQueryEx(h,cursor,C.byref(m),C.sizeof(m)):break
 a=m.BaseAddress or 0; z=m.RegionSize
 if z<=0 or a+z<=cursor:break
 if m.State==0x1000 and m.Protect in (2,4) and m.Type in (0x20000,0x1000000):
  regions.append((a,z,m.Type,m.Protect))
 cursor=a+z
def safe_read(a,n):
 if not any(lo<=a and a+n<=lo+sz for lo,sz,_,_ in regions):return None
 return read(a,n)
hits=[]; scanned=0; skipped=0; started=time.monotonic(); complete=True
for a,z,typ,prot in regions:
 if time.monotonic()-started>45 or scanned>2*1024**3:
  complete=False;break
 for off in range(0,z,1048576):
  n=min(1048576,z-off)
  buf=read(a+off,n)
  if not buf or len(buf)!=n:skipped+=n;continue
  scanned+=n
  pos=buf.find(bytes.fromhex('72000000'))
  while pos>=0:
   loc=a+off+pos
   if loc%4==0 and pos+0x64<=len(buf) and all(int.from_bytes(buf[pos+d:pos+d+4],'little')==v for d,v in [(0x30,133),(0x48,100),(0x60,100)]):
    vals=[]
    for delta in (0,0x30,0x48,0x60,0x6f0,0x720,0x738,0x750):
     raw=safe_read(loc+delta,4)
     vals.append(int.from_bytes(raw,'little') if raw and len(raw)==4 else None)
    if vals[:4]==[114,133,100,100]:
     hits.append(dict(address=hex(loc),rva=hex(loc-base) if base<=loc<base+size else None,type=hex(typ),protect=hex(prot),values=vals))
   pos=buf.find(bytes.fromhex('72000000'),pos+1)
out=dict(time=datetime.datetime.now().astimezone().isoformat(),pid=pid,base=hex(base),known_rva=[hex(r) for r in known],known_values=baseline,coverage_bytes=scanned,failed_bytes=skipped,complete=complete,layout_deltas=[hex(x) for x in (0,0x30,0x48,0x60,0x6f0,0x720,0x738,0x750)],hits=hits)
p=Path('SAN14_camera_work/trade_layout_readonly.json')
p.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(out,ensure_ascii=False),flush=True)
k.CloseHandle(h)
